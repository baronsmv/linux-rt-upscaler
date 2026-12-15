// ============================================================================
//  CRT Scaler
//  ----------
//  Barrel distortion + scanlines + phosphor mask + halation,
//  with anti-ringing Lanczos-2 resampling through warped coordinates.
//
//  Adapted (mostly simplified) from:
//  - CRT-interlaced (cgwg, Themaister, DOLLS):
//      https://github.com/libretro/common-shaders/blob/master/crt/shaders/crt-geom.cg
//  - and Magpie CRT_Geom effect:
//      https://github.com/Blinue/Magpie/blob/main/src/Effects/CRT/CRT_Geom.hlsl
// ============================================================================

/*
    CRT-interlaced

    Copyright (C) 2010-2012 cgwg, Themaister and DOLLS

    This program is free software; you can redistribute it and/or modify it
    under the terms of the GNU General Public License as published by the Free
    Software Foundation; either version 2 of the License, or (at your option)
    any later version.

    (cgwg gave their consent to have the original version of this shader
    distributed under the GPL in this message:

        http://board.byuu.org/viewtopic.php?p=26075#p26075

        "Feel free to distribute my shaders under the GPL. After all, the
        barrel distortion code was taken from the Curvature shader, which is
        under the GPL."
    )
        This shader variant is pre-configured with screen curvature
*/

Texture2D<float4> InputTex : register(t0);
[[vk::image_format("rgba16f")]]
RWTexture2D<float4> OutputTex : register(u0);

cbuffer Constants : register(b0) {
  float4 bgColor;
  uint srcWidth, srcHeight;
  uint dstTotalWidth, dstTotalHeight;
  int dstX, dstY, dstW, dstH;
  float curvature, cornerSize, cornerSmooth, scanlineWeight;
  float scanlinePeriod, scanlineSharpness, maskStrength, brightnessBoost;
  float halationStrength, halationThreshold;
  float _pad0, _pad1;
  int maskType;
  float edgeFalloff;
  float focusFalloff;
  float _pad2;
};

#define PI 3.1415926535897932

// ---------------------------------------------------------------------------
//  Lanczos-2 kernel
// ---------------------------------------------------------------------------
float K2(float x) {
  if (x < 1e-5)
    return 1.0;
  float px = PI * x;
  return 2.0 * sin(px) * sin(px * 0.5) / (px * px);
}

// ---------------------------------------------------------------------------
//  Barrel distortion in content-local [0,1] UV (corrected for 16:9)
// ---------------------------------------------------------------------------
float2 barrel_distort(float2 uv, float k, float aspect) {
  if (k <= 0.0)
    return uv;
  float2 c = uv - 0.5;
  c.x *= aspect;
  float r2 = dot(c, c);
  c *= 1.0 + k * 0.35 * r2;
  c.x /= aspect;
  return c + 0.5;
}

// ---------------------------------------------------------------------------
//  Beam profile: 0 at scanline edges, 1 at scanline centre
// ---------------------------------------------------------------------------
float beam_profile(float frac_y, float sharpness) {
  float d = (frac_y - 0.5) * 2.0;
  return exp(-sharpness * 2.0 * d * d);
}

// ---------------------------------------------------------------------------
//  Phosphor mask families
//  0 = aperture grille (Trinitron): vertical RGB stripes, 3-pixel period
//  1 = slot mask (consumer TV): 6-pixel period, 2-pixel slots, row-staggered
//  2 = shadow mask (PC monitor): 3-pixel period, diagonal dot pattern
// ---------------------------------------------------------------------------
float3 dot_mask(int x, int y, float strength, int maskType) {
  float3 m = float3(1.0, 1.0, 1.0);
  if (maskType == 0) {
    int phase = x % 3;
    if (phase == 0)
      m.r = 1.0 - strength;
    else if (phase == 1)
      m.g = 1.0 - strength;
    else
      m.b = 1.0 - strength;
  } else if (maskType == 1) {
    int phase = (x + (y & 1) * 3) % 6;
    if (phase < 2)
      m.r = 1.0 - strength;
    else if (phase < 4)
      m.g = 1.0 - strength;
    else
      m.b = 1.0 - strength;
  } else {
    int phase = (x + (y & 1)) % 3;
    if (phase == 0)
      m.r = 1.0 - strength;
    else if (phase == 1)
      m.g = 1.0 - strength;
    else
      m.b = 1.0 - strength;
  }
  return m;
}

// ============================================================================
//  Main entry point
// ============================================================================
[numthreads(16, 16, 1)] void main(uint3 dtid : SV_DispatchThreadID) {
  uint2 outPos = dtid.xy;
  if (outPos.x >= dstTotalWidth || outPos.y >= dstTotalHeight)
    return;

  int x = int(outPos.x);
  int y = int(outPos.y);
  if (x < dstX || x >= dstX + dstW || y < dstY || y >= dstY + dstH) {
    OutputTex[outPos] = bgColor;
    return;
  }

  // Content-local UV + curvature
  float2 localUV = (float2(x - dstX, y - dstY) + 0.5) / float2(dstW, dstH);
  float aspect = float(dstW) / float(dstH);
  float2 warpedUV = barrel_distort(localUV, curvature, aspect);
  if (warpedUV.x < 0.0 || warpedUV.x > 1.0 || warpedUV.y < 0.0 ||
      warpedUV.y > 1.0) {
    OutputTex[outPos] = bgColor;
    return;
  }
  float2 edgeDist = min(warpedUV, 1.0 - warpedUV);
  float cornerFactor = edgeDist.x * edgeDist.y * 4.0;

  // Corner rounding
  float cval = 1.0;
  if (cornerSize > 0.0) {
    float2 cd2 = warpedUV;
    cd2 = min(cd2, 1.0 - cd2);
    if (dstW >= dstH)
      cd2.y *= float(dstH) / float(dstW);
    else
      cd2.x *= float(dstW) / float(dstH);
    float2 cdist = float2(cornerSize, cornerSize);
    cd2 = cdist - min(cd2, cdist);
    float cornerDist = length(cd2);
    cval = saturate((cdist.x - cornerDist) * cornerSmooth);
  }

  // Map to source pixel coordinates
  float2 srcCoord = warpedUV * float2(srcWidth, srcHeight);
  float2 pp = srcCoord - 0.5;
  int2 p0 = int2(floor(pp));
  float2 f = pp - float2(p0);

  // Lanczos-2 weights over the 4x4 window
  float4 wx = float4(K2(1.0 + f.x), K2(f.x), K2(1.0 - f.x), K2(2.0 - f.x));
  float4 wy = float4(K2(1.0 + f.y), K2(f.y), K2(1.0 - f.y), K2(2.0 - f.y));
  wx /= dot(wx, 1.0);
  wy /= dot(wy, 1.0);

  // Sample 4x4 with anti-ringing
  float3 accum = 0.0;
  float3 vmin = float3(1e6, 1e6, 1e6);
  float3 vmax = float3(-1e6, -1e6, -1e6);
  [unroll] for (int j = 0; j < 4; j++) {
    [unroll] for (int i = 0; i < 4; i++) {
      int2 sc = clamp(p0 + int2(i - 1, j - 1), int2(0, 0),
                      int2(srcWidth - 1, srcHeight - 1));
      float3 sample_val = InputTex.Load(int3(sc, 0)).rgb;
      accum += sample_val * (wx[i] * wy[j]);
      vmin = min(vmin, sample_val);
      vmax = max(vmax, sample_val);
    }
  }
  accum = clamp(accum, vmin, vmax);
  float3 baseColor = accum;

  // Precomputation for mask and halation
  float strideX = float(srcWidth) / float(dstW);
  float strideY = float(srcHeight) / float(dstH);
  if (curvature > 0.0 && (maskStrength > 0.0 || halationStrength > 0.0)) {
    float invDstW = 1.0 / float(dstW);
    float invDstH = 1.0 / float(dstH);
    float2 wpX =
        barrel_distort(localUV + float2(invDstW, 0.0), curvature, aspect);
    float2 wpY =
        barrel_distort(localUV + float2(0.0, invDstH), curvature, aspect);
    strideX = abs(wpX.x - warpedUV.x) * float(srcWidth);
    strideY = abs(wpY.y - warpedUV.y) * float(srcHeight);
  }
  float focusWidening = 1.0 + focusFalloff * (1.0 - cornerFactor) * 2.0;
  strideX *= focusWidening;
  strideY *= focusWidening;
  float phaseX = warpedUV.x * float(srcWidth);
  float phaseY = warpedUV.y * float(srcHeight);

  // Scanlines
  float scanlineCount = float(dstH) / max(scanlinePeriod, 1.0);
  float virtualRow = warpedUV.y * scanlineCount;
  float effectiveSharpness =
      scanlineSharpness * (1.0 - focusFalloff * (1.0 - cornerFactor));
  float subStride = 1.0 / (3.0 * max(scanlinePeriod, 1.0));
  float scanMod =
      (beam_profile(frac(virtualRow - subStride), effectiveSharpness) +
       beam_profile(frac(virtualRow), effectiveSharpness) +
       beam_profile(frac(virtualRow + subStride), effectiveSharpness)) /
      3.0;
  accum *= lerp(1.0 - scanlineWeight, 1.0, scanMod);

  // Phosphor mask
  if (maskStrength > 0.0) {
    float3 mask_acc = float3(0.0, 0.0, 0.0);
    if (maskStrength > 0.4) {
      // 6x6 mask
      float stepX = strideX / 6.0;
      float stepY = strideY / 6.0;
      [unroll] for (int sy = 0; sy < 6; sy++) {
        [unroll] for (int sx = 0; sx < 6; sx++) {
          float ox = (float(sx) - 2.5) * stepX;
          float oy = (float(sy) - 2.5) * stepY;
          int mx = max(0, int(phaseX + ox));
          int my = max(0, int(phaseY + oy));
          mask_acc += dot_mask(mx, my, maskStrength, maskType);
        }
      }
      accum *= mask_acc * (1.0 / 36.0);
    } else {
      // 4x4 mask
      float stepX = strideX / 4.0;
      float stepY = strideY / 4.0;
      [unroll] for (int sy = 0; sy < 4; sy++) {
        [unroll] for (int sx = 0; sx < 4; sx++) {
          float ox = (float(sx) - 1.5) * stepX;
          float oy = (float(sy) - 1.5) * stepY;
          int mx = max(0, int(phaseX + ox));
          int my = max(0, int(phaseY + oy));
          mask_acc += dot_mask(mx, my, maskStrength, maskType);
        }
      }
      accum *= mask_acc * (1.0 / 16.0);
    }
  }

  // Edge falloff
  if (edgeFalloff > 0.0) {
    accum *= 1.0 - (1.0 - cornerFactor) * edgeFalloff;
  }

  // Halation
  if (halationStrength > 0.0) {
    float lum = dot(baseColor, float3(0.2126, 0.7152, 0.0722));
    float glow = saturate((lum - halationThreshold) /
                          max(1.0 - halationThreshold, 1e-4));

    // Vertical
    accum += baseColor * (1.0 - scanMod) * glow * halationStrength;

    // Horizontal
    int warpY = clamp(int(phaseY), 0, srcHeight - 1);
    int leftX = max(0, int(phaseX - strideX));
    int rightX = min(srcWidth - 1, int(phaseX + strideX));
    float3 leftBase = InputTex.Load(int3(leftX, warpY, 0)).rgb;
    float3 rightBase = InputTex.Load(int3(rightX, warpY, 0)).rgb;
    float leftLum = dot(leftBase, float3(0.2126, 0.7152, 0.0722));
    float rightLum = dot(rightBase, float3(0.2126, 0.7152, 0.0722));
    float leftGlow = saturate((leftLum - halationThreshold) /
                              max(1.0 - halationThreshold, 1e-4));
    float rightGlow = saturate((rightLum - halationThreshold) /
                               max(1.0 - halationThreshold, 1e-4));
    accum +=
        (leftBase * leftGlow + rightBase * rightGlow) * 0.1 * halationStrength;
  }

  // Brightness compensation
  accum *= brightnessBoost;

  // Fade into bgColor at the corners
  accum = lerp(bgColor.rgb, accum, cval);

  OutputTex[outPos] = float4(accum, 1.0);
}