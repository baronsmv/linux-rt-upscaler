<?xml version="1.0" encoding="utf-8"?>
<!DOCTYPE TS>
<TS version="2.1" language="es">
  <context>
    <name>AboutDialog</name>
    <message>
      <location filename="../dialogs/about.py" line="82" />
      <source>About</source>
      <translation>Acerca de</translation>
    </message>
    <message>
      <location filename="../dialogs/about.py" line="107" />
      <source>Real-Time Upscaler</source>
      <comment>Name of the application</comment>
      <translation>Escalador en Tiempo Real</translation>
    </message>
    <message>
      <location filename="../dialogs/about.py" line="114" />
      <source>Version {0}</source>
      <comment>Version of the upscaler</comment>
      <translation>Versión {0}</translation>
    </message>
    <message>
      <location filename="../dialogs/about.py" line="122" />
      <source>A real-time SRCNN upscaler for any X-Window on GNU/Linux.</source>
      <comment>Description of the upscaler</comment>
      <translation>Un escalador SRCNN en tiempo real para cualquier ventana X en GNU/Linux.</translation>
    </message>
    <message>
      <location filename="../dialogs/about.py" line="137" />
      <source>Close</source>
      <comment>Close button</comment>
      <translation>Cerrar</translation>
    </message>
  </context>
  <context>
    <name>AdvancedTab</name>
    <message>
      <location filename="../sidebars/tabs/advanced.py" line="26" />
      <source>Advanced</source>
      <comment>Name of a settings tab</comment>
      <translation>Avanzado</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/advanced.py" line="35" />
      <source>Tile-based processing</source>
      <comment>Settings section</comment>
      <translation>Procesamiento por bloques</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/advanced.py" line="37" />
      <source>Enable tile mode</source>
      <comment>Label of setting (must be short)</comment>
      <translation>Habilitar procesamiento por bloques</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/advanced.py" line="42" />
      <source>Process only the parts of the frame that have changed, using small tiles.
Best for mostly static content, such as text editors or visual novels.
When disabled, the entire frame is processed at once, better for video or fast-moving content.</source>
      <comment>Description of a setting (tooltip)</comment>
      <translation>Procesa sólo las partes del fotograma que han cambiado, usando pequeños bloques.
Esto es mejor para contenido más estático, como editores de texto o novelas visuales.
Cuando está deshabilitado, el fotograma entero es procesado, lo que es mejor para videos o contenido dinámico.</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/advanced.py" line="50" />
      <source>Damage tracking</source>
      <comment>Label of setting (must be short)</comment>
      <translation>Seguimiento de daño</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/advanced.py" line="55" />
      <source>Send only the changed parts of the frame to the GPU, instead of the whole image.
Disable this if you see glitches that may be caused by missed updates.</source>
      <comment>Description of a setting (tooltip)</comment>
      <translation>Manda a la GPU sólo las partes del fotograma que han cambiado, en lugar de toda la imagen.
Deshabilita esto si ves artefactos que pudieran deberse a actualizaciones omitidas de la imagen.</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/advanced.py" line="62" />
      <source>Tile size</source>
      <comment>Label of setting (must be short)</comment>
      <translation>Tamaño del bloque</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/advanced.py" line="69" />
      <source>Size of each tile in pixels.
Smaller tiles update more precisely but use more CPU.
Values that are multiples of 32 usually perform best.
Recommended range: 32 - 128.</source>
      <comment>Description of a setting (tooltip)</comment>
      <translation>Tamaño (en píxeles) de cada uno de los bloques.
Bloques más pequeños se actualizan con más precisión pero usan más CPU.
Valores múltiplos de 32 generalmente ofrecen mejor rendimiento.
Rango recomendado: 32 - 128.</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/advanced.py" line="78" />
      <source>Context margin</source>
      <comment>Label of setting (must be short)</comment>
      <translation>Margen de contexto</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/advanced.py" line="85" />
      <source>Extra pixels added around each tile to give the neural network more context.
Larger margins can improve quality at tile edges but increase processing.
Recommended range: 4 - 24.</source>
      <comment>Description of a setting (tooltip)</comment>
      <translation>Píxeles adicionales alrededor de cada bloque para proporcionar más contexto a la red neuronal.
Valores más amplios pueden mejorar la calidad en los bordes de los bloques, pero usan más GPU.
Rango recomendado: 4 - 24.</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/advanced.py" line="93" />
      <source>Max tiles per frame</source>
      <comment>Label of setting (must be short)</comment>
      <translation>Límite de bloques</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/advanced.py" line="100" />
      <source>Maximum number of changed tiles to process per frame.
If more tiles than this need updating, the whole frame will be processed instead.
Recommended range: 4 - 32.</source>
      <comment>Description of a setting (tooltip)</comment>
      <translation>Límite de bloques a procesar por fotograma.
Si es necesario actualizar más bloques que esta cantidad, se procesará el fotograma completo en su lugar.
Rango recomendado: 4 - 32.</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/advanced.py" line="108" />
      <source>Area threshold</source>
      <comment>Label of setting (must be short)</comment>
      <translation>Umbral de área %</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/advanced.py" line="116" />
      <source>If more than this percentage of the frame has changed, the whole frame will be processed instead of individual tiles.
Lower values switch to full-frame processing sooner.
Recommended range: 15% - 50%.</source>
      <comment>Description of a setting (tooltip)</comment>
      <translation>Si un fotograma cambia más que este porcentaje, se procesará el fotograma completo en lugar de bloques.
Valores más bajos cambian al procesamiento completo antes.
Rango recomendado: 15 % - 50 %.</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/advanced.py" line="126" />
      <source>Timing</source>
      <comment>Settings section</comment>
      <translation>Tiempo</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/advanced.py" line="128" />
      <source>Frame timeout (ms)</source>
      <comment>Label of setting (must be short)</comment>
      <translation>Espera de fotograma (ms)</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/advanced.py" line="135" />
      <source>Maximum time to wait for the GPU to finish the previous frame.
Lower values reduce waiting time but may cause dropped frames.
Recommended range: 17 (1/60 s) - 1000 (1 s).</source>
      <comment>Description of a setting (tooltip)</comment>
      <translation>Tiempo máximo de espera para que la GPU termine un fotograma.
Valores bajos reducen el tiempo de espera pero pueden producirse omisiones de fotogramas.
Rango recomendado: 17 (1/60 s) - 1000 (1 s).</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/advanced.py" line="143" />
      <source>Daemon poll (s)</source>
      <comment>Label of setting (must be short)</comment>
      <translation>Sondeo daemon (s)</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/advanced.py" line="151" />
      <source>How often the background service checks for matching windows.</source>
      <comment>Description of a setting (tooltip)</comment>
      <translation>Con qué frecuencia el servicio en segundo plano busca ventanas coincidentes.</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/advanced.py" line="157" />
      <source>Focus poll (s)</source>
      <comment>Label of setting (must be short)</comment>
      <translation>Sondeo de foco (s)</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/advanced.py" line="165" />
      <source>How often the program checks which window is currently active.</source>
      <comment>Description of a setting (tooltip)</comment>
      <translation>Con qué frecuencia el programa comprueba qué ventana está activa actualmente.</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/advanced.py" line="171" />
      <source>Pipeline idle (s)</source>
      <comment>Label of setting (must be short)</comment>
      <translation>Inactividad del proceso(s)</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/advanced.py" line="179" />
      <source>How often the program checks its internal state when no changes are detected.</source>
      <comment>Description of a setting (tooltip)</comment>
      <translation>Con qué frecuencia el programa comprueba su estado interno cuando no se detectan cambios.</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/advanced.py" line="186" />
      <source>Error Recovery</source>
      <comment>Settings section</comment>
      <translation>Recuperación de errores</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/advanced.py" line="188" />
      <source>Max capture failures</source>
      <comment>Label of setting (must be short)</comment>
      <translation>Límite de fallos de captura</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/advanced.py" line="196" />
      <source>Number of consecutive frame capture failures before the program stops.</source>
      <comment>Description of a setting (tooltip)</comment>
      <translation>Número de fallos consecutivos en la captura de fotogramas antes de que el programa se detenga.</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/advanced.py" line="202" />
      <source>Capture failure delay (s)</source>
      <comment>Label of setting (must be short)</comment>
      <translation>Retardo de fallos (s)</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/advanced.py" line="210" />
      <source>Delay after a capture failure before trying again.</source>
      <comment>Description of a setting (tooltip)</comment>
      <translation>Retraso tras un fallo de captura antes de volver a intentarlo.</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/advanced.py" line="216" />
      <source>Swapchain debounce (s)</source>
      <comment>Label of setting (must be short)</comment>
      <translation>Espera de recreación (s)</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/advanced.py" line="224" />
      <source>Minimum time between two Vulkan swapchain recreations.
This prevents unnecessary rebuilds of the rendering pipeline.</source>
      <comment>Description of a setting (tooltip)</comment>
      <translation>Tiempo mínimo entre dos recreaciones de la cadena de intercambio (swapchain) de Vulkan.
Esto evita reconstrucciones innecesarias del pipeline de renderizado.</translation>
    </message>
  </context>
  <context>
    <name>ColorPickerRow</name>
    <message>
      <location filename="../sidebars/controls/color.py" line="97" />
      <source>Choose Background Color</source>
      <translation>Elija un color de fondo</translation>
    </message>
  </context>
  <context>
    <name>ConfirmDialog</name>
    <message>
      <location filename="../dialogs/confirm.py" line="52" />
      <source>Save them before closing, discard them, or cancel to stay.</source>
      <comment>Dialog secondary text</comment>
      <translation>Guárdalos antes de cerrar, descártalos, o cancela para permanecer.</translation>
    </message>
    <message>
      <location filename="../dialogs/confirm.py" line="57" />
      <source>Save and close</source>
      <comment>Dialog button</comment>
      <translation>Guardar y cerrar</translation>
    </message>
    <message>
      <location filename="../dialogs/confirm.py" line="60" />
      <source>Discard and close</source>
      <comment>Dialog button</comment>
      <translation>Descartar y cerrar</translation>
    </message>
    <message>
      <location filename="../dialogs/confirm.py" line="64" />
      <source>Save them before switching, discard them, or cancel to stay.</source>
      <comment>Dialog secondary text</comment>
      <translation>Guárdalos antes de cambiar, descártalos, o cancela para permanecer.</translation>
    </message>
    <message>
      <location filename="../dialogs/confirm.py" line="69" />
      <source>Save and switch</source>
      <comment>Dialog button</comment>
      <translation>Guardar y cambiar</translation>
    </message>
    <message>
      <location filename="../dialogs/confirm.py" line="72" />
      <source>Discard and switch</source>
      <comment>Dialog button</comment>
      <translation>Descartar y cambiar</translation>
    </message>
    <message>
      <location filename="../dialogs/confirm.py" line="79" />
      <source>Unsaved changes</source>
      <comment>Dialog title</comment>
      <translation>Cambios sin guardar</translation>
    </message>
    <message>
      <location filename="../dialogs/confirm.py" line="82" />
      <source>You have unsaved changes in the current configuration.</source>
      <comment>Dialog main text</comment>
      <translation>Tienes cambios sin guardar en la configuración actual.</translation>
    </message>
    <message>
      <location filename="../dialogs/confirm.py" line="93" />
      <source>Cancel</source>
      <comment>Dialog button</comment>
      <translation>Cancelar</translation>
    </message>
  </context>
  <context>
    <name>DisplayTab</name>
    <message>
      <location filename="../sidebars/tabs/display.py" line="33" />
      <source>Auto (best)</source>
      <comment>GPU automatic device option</comment>
      <translation>Automático (mejor)</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/display.py" line="36" />
      <source>Display</source>
      <comment>Name of a settings tab</comment>
      <translation>Pantalla</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/display.py" line="45" />
      <source>Devices</source>
      <comment>Settings section</comment>
      <translation>Dispositivos</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/display.py" line="47" />
      <source>Monitor</source>
      <comment>Label of setting (must be short)</comment>
      <translation>Monitor</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/display.py" line="53" />
      <source>Monitor used for upscaling: the primary monitor, multi-monitor, or a specific output name (for example, HDMI-1).</source>
      <comment>Description of a setting (tooltip)</comment>
      <translation>Monitor utilizado para el escalado: el monitor primario, multi-monitor, o un nombre específico (por ejemplo, HDMI-1).</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/display.py" line="66" />
      <source>GPU</source>
      <comment>Label of setting (must be short)</comment>
      <translation>GPU</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/display.py" line="76" />
      <source>GPU used for upscaling.
Select '{0}' to automatically use the most powerful available GPU.</source>
      <comment>Description of a setting (tooltip)</comment>
      <translation>GPU utilizada para el escalado.
Selecciona '{0}' para utilizar la GPU más potente disponible.</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/display.py" line="84" />
      <source>V-Sync</source>
      <comment>Settings section</comment>
      <translation>V-Sync</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/display.py" line="86" />
      <source>Presentation mode</source>
      <comment>Label of setting (must be short)</comment>
      <translation>Modo de presentación</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/display.py" line="92" />
      <source>Vulkan presentation mode:
• fifo: VSync on, lowest power, no tearing
• mailbox: tear-free, lower latency, higher power
• immediate: no VSync, lowest latency, may tear</source>
      <comment>Description of a setting (tooltip). Do not translate fifo, mailbox and immediate: they are Vulkan presentation mode identifiers.</comment>
      <translation>Modos de presentación de Vulkan:
• fifo: VSync activado, menor consumo de energía, sin tearing
• mailbox: sin *tearing*, menor latencia, mayor consumo de energía
• immediate: sin VSync, latencia mínima, posible tearing</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/display.py" line="103" />
      <source>Limit FPS</source>
      <comment>Label of setting (must be short)</comment>
      <translation>Limitar FPS</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/display.py" line="108" />
      <source>Enable a maximum frame rate.
For best results, use the 'mailbox' presentation mode when limiting FPS.</source>
      <comment>Description of a setting (tooltip)</comment>
      <translation>Habilita una velocidad de fotogramas máxima.
Para obtener mejores resultados, usa el modo de presentación 'mailbox' al limitar FPS.</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/display.py" line="115" />
      <source>Max FPS</source>
      <comment>Label of setting (must be short)</comment>
      <translation>Límite de FPS</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/display.py" line="126" />
      <source>Target maximum frames per second.</source>
      <comment>Description of a setting (tooltip)</comment>
      <translation>Velocidad de fotogramas máxima.</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/display.py" line="134" />
      <source>Scale factor</source>
      <comment>Settings section</comment>
      <translation>Factor de escala</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/display.py" line="136" />
      <source>Auto scale</source>
      <comment>Label of setting (must be short)</comment>
      <translation>Auto-escalado</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/display.py" line="141" />
      <source>Automatically detect the correct scale factor based on the physical monitor resolution.</source>
      <comment>Description of a setting (tooltip)</comment>
      <translation>Detecta automáticamente el factor de escala correcto, basado en la resolución del monitor físico.</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/display.py" line="147" />
      <source>Scale factor</source>
      <comment>Label of setting (must be short)</comment>
      <translation>Factor de escala</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/display.py" line="159" />
      <source>Set the scale factor manually as a percentage (for example, 1.50 for 150% scaling).
Only available when Auto Scale is off.</source>
      <comment>Description of a setting (tooltip)</comment>
      <translation>Factor de escala manual, como un porcentaje (por ejemplo, 1.50 para una escala del 150%).
Solo disponible cuando Auto-escalado está desactivado.</translation>
    </message>
  </context>
  <context>
    <name>EffectsTab</name>
    <message>
      <location filename="../sidebars/tabs/effects.py" line="26" />
      <source>Effects</source>
      <comment>Name of a settings tab</comment>
      <translation>Efectos</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/effects.py" line="35" />
      <source>Debanding</source>
      <comment>Settings section</comment>
      <translation>Supresión de bandas</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/effects.py" line="37" />
      <source>Enable deband</source>
      <comment>Label of setting (must be short)</comment>
      <translation>Habilitar supresión de bandas</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/effects.py" line="42" />
      <source>Reduce banding in smooth gradients before upscaling.
Only useful if you notice banding in skies, fog, and other large smooth areas.</source>
      <comment>Description of a setting (tooltip)</comment>
      <translation>Elimina bandas de color en degradados suaves antes del escalado.
Solo es útil si observas bandas de color (color banding) en cielos, niebla y otras áreas uniformes.</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/effects.py" line="232" />
      <location filename="../sidebars/tabs/effects.py" line="169" />
      <location filename="../sidebars/tabs/effects.py" line="108" />
      <location filename="../sidebars/tabs/effects.py" line="78" />
      <location filename="../sidebars/tabs/effects.py" line="49" />
      <source>Strength</source>
      <comment>Label of setting (must be short)</comment>
      <translation>Magnitud</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/effects.py" line="57" />
      <source>Debanding intensity.
Recommended range: 0.10 - 0.30.</source>
      <comment>Description of a setting (tooltip)</comment>
      <translation>Intensidad de la eliminación de bandas de color.
Rango recomendado: 0.10 - 0.30.</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/effects.py" line="65" />
      <source>CAS sharpening</source>
      <comment>Settings section</comment>
      <translation>Nitidez CAS</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/effects.py" line="67" />
      <source>Enable CAS</source>
      <comment>Label of setting (must be short)</comment>
      <translation>Habilitar CAS</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/effects.py" line="72" />
      <source>Contrast Adaptive Sharpening: enhances text and line art contrast.</source>
      <comment>Description of a setting (tooltip)</comment>
      <translation>Contrast Adaptive Sharpening: mejora el contraste del texto y del arte lineal.</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/effects.py" line="86" />
      <source>Sharpening amount.
Recommended range: 0.20 - 0.50.</source>
      <comment>Description of a setting (tooltip)</comment>
      <translation>Magnitud del contraste.
Rango recomendado: 0.20 - 0.50.</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/effects.py" line="94" />
      <source>Bloom (glow)</source>
      <comment>Settings section</comment>
      <translation>Resplandor (brillo)</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/effects.py" line="96" />
      <source>Enable bloom</source>
      <comment>Label of setting (must be short)</comment>
      <translation>Habilitar resplandor</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/effects.py" line="101" />
      <source>Soft glow around bright areas, for a cinematic look.
May introduce halos, especially with white text.</source>
      <comment>Description of a setting (tooltip)</comment>
      <translation>Un suave resplandor alrededor de zonas brillantes, que crea un efecto cinematográfico.
Puede generar halos, especialmente con texto blanco.</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/effects.py" line="116" />
      <source>Bloom intensity.
Recommended range: 0.02 - 0.06.</source>
      <comment>Description of a setting (tooltip)</comment>
      <translation>Intensidad del resplandor.
Rango recomendado: 0.02 - 0.06.</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/effects.py" line="124" />
      <source>Threshold</source>
      <comment>Label of setting (must be short)</comment>
      <translation>Límite</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/effects.py" line="132" />
      <source>Brightness cutoff for bloom.
Only pixels brighter than this value will glow.</source>
      <comment>Description of a setting (tooltip)</comment>
      <translation>Umbral de brillo.
Solo píxeles más brillantes que este valor emitirán resplandor.</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/effects.py" line="185" />
      <location filename="../sidebars/tabs/effects.py" line="141" />
      <source>Radius</source>
      <comment>Label of setting (must be short)</comment>
      <translation>Radio</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/effects.py" line="148" />
      <source>Blur radius in pixels. Larger radii spread the glow further.</source>
      <comment>Description of a setting (tooltip)</comment>
      <translation>Radio del resplandor en píxeles. Radios mayores extienden más el resplandor.</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/effects.py" line="156" />
      <source>Vignette</source>
      <comment>Settings section</comment>
      <translation>Viñetado</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/effects.py" line="158" />
      <source>Enable vignette</source>
      <comment>Label of setting (must be short)</comment>
      <translation>Habilitar viñetado</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/effects.py" line="163" />
      <source>Radial darkening of screen edges, drawing focus to the center.</source>
      <comment>Description of a setting (tooltip)</comment>
      <translation>Oscurecimiento radial de los bordes de la pantalla, dirigiendo la atención hacia el centro.</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/effects.py" line="177" />
      <source>Edge darkening intensity.
Recommended range: 0.30 - 0.60.</source>
      <comment>Description of a setting (tooltip)</comment>
      <translation>Intensidad del oscurecimiento de los bordes.
Rango recomendado: 0.30 - 0.60.</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/effects.py" line="193" />
      <source>Distance from center where darkening begins.
Higher values keep the center brighter.</source>
      <comment>Description of a setting (tooltip)</comment>
      <translation>Distancia desde el centro donde comienza el oscurecimiento.
Valores más altos mantienen el centro más brillante.</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/effects.py" line="202" />
      <source>Falloff</source>
      <comment>Label of setting (must be short)</comment>
      <translation>Atenuación</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/effects.py" line="210" />
      <source>Softness of the vignette transition. Low values = gentle, high values = sharp ring.</source>
      <comment>Description of a setting (tooltip)</comment>
      <translation>Suavidad de la transición del viñeteado.
Valores bajos lo hacen más suave, mientras que valores altos lo definen con más intensidad.</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/effects.py" line="219" />
      <source>Film grain</source>
      <comment>Settings section</comment>
      <translation>Grano de película</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/effects.py" line="221" />
      <source>Enable grain</source>
      <comment>Label of setting (must be short)</comment>
      <translation>Habilitar grano de película</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/effects.py" line="226" />
      <source>Simulated film grain look.</source>
      <comment>Description of a setting (tooltip)</comment>
      <translation>Apariencia de grano de película.</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/effects.py" line="240" />
      <source>Grain intensity.
Recommended range: 0.10 - 0.20.</source>
      <comment>Description of a setting (tooltip)</comment>
      <translation>Intensidad del grano de película.
Rango recomendado: 0.10 - 0.20.</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/effects.py" line="248" />
      <source>Size</source>
      <comment>Label of setting (must be short)</comment>
      <translation>Tamaño</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/effects.py" line="256" />
      <source>Particle size of the grain.
Larger values produce coarser, more visible grain.</source>
      <comment>Description of a setting (tooltip)</comment>
      <translation>Tamaño de partícula del grano de película.
Valores más altos producen un grano más grueso y visible.</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/effects.py" line="265" />
      <source>Color grading</source>
      <comment>Settings section</comment>
      <translation>Ajuste de color (3D LUT)</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/effects.py" line="267" />
      <source>Enable LUT</source>
      <comment>Label of setting (must be short)</comment>
      <translation>Habilitar LUT</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/effects.py" line="272" />
      <source>Apply a color grading preset (LUT) to change the look of the window.</source>
      <comment>Description of a setting (tooltip)</comment>
      <translation>Aplica un ajuste preestablecido de gradación de color (LUT) para cambiar el aspecto de la ventana.</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/effects.py" line="278" />
      <source>Preset</source>
      <comment>Label of setting (must be short)</comment>
      <translation>Ajuste preestablecido</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/effects.py" line="284" />
      <source>Built-in color grading preset (warm, cool, film, sepia, etc.).</source>
      <comment>Description of a setting (tooltip)</comment>
      <translation>Ajuste preestablecido de gradación de color integrado (cálido (warm, frío (cool), cine (film), sepia, etc.).</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/effects.py" line="292" />
      <source>Intensity</source>
      <comment>Label of setting (must be short)</comment>
      <translation>Intensidad</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/effects.py" line="300" />
      <source>Blend between original and graded image.</source>
      <comment>Description of a setting (tooltip)</comment>
      <translation>Mezcla entre la imagen original y la gradación de color.</translation>
    </message>
  </context>
  <context>
    <name>ExtrasTab</name>
    <message>
      <location filename="../sidebars/tabs/extras.py" line="25" />
      <source>Extras</source>
      <comment>Name of a settings tab</comment>
      <translation>Extras</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/extras.py" line="34" />
      <source>Screenshot</source>
      <comment>Settings section</comment>
      <translation>Capturas de pantalla</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/extras.py" line="36" />
      <source>Directory</source>
      <comment>Label of setting (must be short)</comment>
      <translation>Directorio</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/extras.py" line="41" />
      <source>Folder where screenshots are saved.</source>
      <comment>Description of a setting (tooltip)</comment>
      <translation>Directorio donde las capturas de pantalla son guardadas.</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/extras.py" line="47" />
      <source>Template</source>
      <comment>Label of setting (must be short)</comment>
      <translation>Plantilla</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/extras.py" line="52" />
      <source>Filename template for screenshots. You can use these placeholders:
• {timestamp}: capture time (supports strftime, for example {timestamp:%Y-%m-%d-%H-%M-%S})
• {title}: current window title
• {profile}: active profile name (or the window title if no profile)
• {model}: active upscaling model
• {width}: upscaled image width
• {height}: upscaled image height</source>
      <comment>Description of a setting (tooltip). Keep all placeholders exactly as they are, including braces, for example {timestamp} and the strftime format inside it.</comment>
      <translation>Plantilla de nombre de archivo para capturas de pantalla. Puedes utilizar estos marcadores de posición:
• {timestamp}: hora de la captura (admite strftime; por ejemplo, {timestamp:%Y-%m-%d-%H-%M-%S})
• {title}: título de la ventana actual
• {profile}: nombre del perfil activo (o el título de la ventana si no hay perfil)
• {model}: modelo de escalado activo
• {width}: anchura de la imagen escalada
• {height}: altura de la imagen escalada</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/extras.py" line="68" />
      <source>On-Screen Display</source>
      <comment>Settings section</comment>
      <translation>Mensajes en pantalla</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/extras.py" line="70" />
      <source>Show OSD</source>
      <comment>Label of setting (must be short)</comment>
      <translation>Mostrar OSD</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/extras.py" line="75" />
      <source>Show on-screen messages when the model, window geometry, or zoom changes, or after taking a screenshot.</source>
      <comment>Description of a setting (tooltip)</comment>
      <translation>Muestra mensajes en pantalla cuando se cambia el modelo, la geometría de la ventana o el zoom, o al realizar una captura de pantalla.</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/extras.py" line="82" />
      <source>Duration (s)</source>
      <comment>Label of setting (must be short)</comment>
      <translation>Duración (s)</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/extras.py" line="90" />
      <source>How many seconds on-screen messages remain visible before fading out.</source>
      <comment>Description of a setting (tooltip)</comment>
      <translation>Cuántos segundos permanecen visibles los mensajes en pantalla antes de desvanecerse.</translation>
    </message>
  </context>
  <context>
    <name>FilterBar</name>
    <message>
      <location filename="../grid/filter.py" line="35" />
      <source>Filter windows</source>
      <comment>Filter windows search bar placeholder</comment>
      <translation>Filtrar ventanas</translation>
    </message>
  </context>
  <context>
    <name>FontPickerDialog</name>
    <message>
      <location filename="../dialogs/font.py" line="36" />
      <source>Select font</source>
      <comment>Font picker dialog title</comment>
      <translation>Seleccionar fuente</translation>
    </message>
    <message>
      <location filename="../dialogs/font.py" line="46" />
      <source>Filter</source>
      <comment>Font picker filter placeholder</comment>
      <translation>Filtro</translation>
    </message>
    <message>
      <location filename="../dialogs/font.py" line="60" />
      <source>Preview</source>
      <comment>Font picker preview label</comment>
      <translation>Previsualización</translation>
    </message>
    <message>
      <location filename="../dialogs/font.py" line="64" />
      <source>The quick brown fox jumps over the lazy dog. 0123456789</source>
      <comment>Font picker preview text</comment>
      <translatorcomment>Used a common spanish pangram used by KDE and others.</translatorcomment>
      <translation>Jovencillo emponzoñado de whisky, ¡qué figurota exhibe!</translation>
    </message>
  </context>
  <context>
    <name>FontPickerRow</name>
    <message>
      <location filename="../sidebars/controls/font.py" line="66" />
      <source>Reset to system font</source>
      <comment>Font row reset tooltip</comment>
      <translation>Restablecer a la fuente del sistema</translation>
    </message>
  </context>
  <context>
    <name>GeneralTab</name>
    <message>
      <location filename="../sidebars/tabs/general.py" line="32" />
      <source>General</source>
      <comment>Name of a settings tab</comment>
      <translation>General</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/general.py" line="41" />
      <source>Upscaling model</source>
      <comment>Settings section</comment>
      <translation>Modelo de escalado</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/general.py" line="43" />
      <source>Model</source>
      <comment>Label of setting (must be short)</comment>
      <translation>Modelo</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/general.py" line="49" />
      <source>Upscaling SRCNN model to use.
All models upscale to 2x, and are ordered from lowest to highest quality.
Rightmost models are deeper and slower, but produce better results.
The value 'none' disables SRCNN processing and uses only the selected scaler (upsampler/downsampler).</source>
      <comment>Description of a setting (tooltip). Do not translate 'none', since it's a model identifier</comment>
      <translation>Modelo SRCNN de escalado a utilizar.
Todos los modelos realizan un escalado 2x y están ordenados de menor a mayor calidad.
Los modelos más a la derecha son más profundos y lentos, pero ofrecen mejores resultados.
El valor 'none' desactiva el procesamiento SRCNN y utiliza únicamente el remuestrador seleccionado (sobremuestrador/submuestrador).</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/general.py" line="59" />
      <source>Double upscale (4x)</source>
      <comment>Label of setting (must be short)</comment>
      <translation>Escalado doble (4x)</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/general.py" line="64" />
      <source>Perform two 2x upscales in a row for a total of 4x (for example, 720p to 2880p).
Useful for high-resolution screens (4K) and low-resolution sources.
Uses more GPU power.</source>
      <comment>Description of a setting (tooltip)</comment>
      <translation>Realiza dos escalados 2x consecutivos para obtener un total de 4x (por ejemplo, de 720p a 2880p).
Útil para pantallas de alta resolución (4K) y fuentes de baja resolución.
Consume más recursos de la GPU.</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/general.py" line="74" />
      <source>Focus tracking</source>
      <comment>Settings section</comment>
      <translation>Seguimiento del foco</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/general.py" line="76" />
      <source>Follow focus</source>
      <comment>Label of setting (must be short)</comment>
      <translation>Seguir foco</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/general.py" line="81" />
      <source>Automatically upscale the window that currently has focus.
Useful when working with multiple windows.</source>
      <comment>Description of a setting (tooltip)</comment>
      <translation>Escala automáticamente la ventana que tenga el foco actualmente.
Útil al trabajar con varias ventanas.</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/general.py" line="88" />
      <source>Pause on focus loss</source>
      <comment>Label of setting (must be short)</comment>
      <translation>Pausa al perder foco</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/general.py" line="93" />
      <source>Hide the upscaled overlay when the target window loses focus, and show it again when focus returns.
Turn off to keep the overlay always visible.</source>
      <comment>Description of a setting (tooltip)</comment>
      <translation>Oculta la ventana de escalado cuando la ventana original pierde el foco, y vuelve a mostrarla cuando lo recupere.
Desactiva esta opción para mantener la ventana de escalado siempre visible.</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/general.py" line="101" />
      <source>Automatic Upscaling</source>
      <comment>Settings section</comment>
      <translation>Escalado Automático</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/general.py" line="104" />
      <source>Exclude from daemon mode</source>
      <comment>Label of setting (must be short)</comment>
      <translation>Excluir de modo daemon</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/general.py" line="109" />
      <source>When daemon mode is active, this profile will not be used to automatically upscale matching windows.</source>
      <comment>Description of a setting (tooltip)</comment>
      <translation>Cuando el modo daemon está activo, este perfil no se utilizará para escalar automáticamente las ventanas que coincidan.</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/general.py" line="117" />
      <source>Daemon mode</source>
      <comment>Label of setting (must be short)</comment>
      <translation>Modo daemon</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/general.py" line="122" />
      <source>When enabled, a background process automatically upscales any window that matches a profile.
Turn off to manually select a window from the grid.</source>
      <comment>Description of a setting (tooltip)</comment>
      <translation>Si esta opción está habilitada, un proceso en segundo plano escalará automáticamente cualquier ventana que coincida con un perfil.
Desactiva esta opción para seleccionar manualmente una ventana de la cuadrícula.</translation>
    </message>
  </context>
  <context>
    <name>HotkeyCaptureButton</name>
    <message>
      <location filename="../sidebars/controls/hotkey.py" line="171" />
      <source>Press keys…</source>
      <comment>Hotkey recording prompt</comment>
      <translation>Presione teclas…</translation>
    </message>
    <message>
      <location filename="../sidebars/controls/hotkey.py" line="214" />
      <source>Needs a modifier</source>
      <comment>Hotkey recording error</comment>
      <translation>Requiere un modificador</translation>
    </message>
    <message>
      <location filename="../sidebars/controls/hotkey.py" line="255" />
      <source>(unbound)</source>
      <comment>Displayed when no hotkey is bound</comment>
      <translation>(sin asignar)</translation>
    </message>
  </context>
  <context>
    <name>HotkeyRow</name>
    <message>
      <location filename="../sidebars/controls/hotkey.py" line="296" />
      <source>Clear binding</source>
      <comment>Hotkey row clear button tooltip</comment>
      <translation>Borrar asignación</translation>
    </message>
  </context>
  <context>
    <name>HotkeysTab</name>
    <message>
      <location filename="../sidebars/tabs/hotkeys.py" line="28" />
      <source>Hotkeys</source>
      <comment>Name of a settings tab</comment>
      <translation>Teclas de acceso rápido</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/hotkeys.py" line="38" />
      <source>Session</source>
      <comment>Hotkey group title</comment>
      <translation>Sesión</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/hotkeys.py" line="39" />
      <source>View</source>
      <comment>Hotkey group title</comment>
      <translation>Vista</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/hotkeys.py" line="40" />
      <source>Zooming</source>
      <comment>Hotkey group title</comment>
      <translation>Zoom</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/hotkeys.py" line="41" />
      <source>Panning</source>
      <comment>Hotkey group title</comment>
      <translation>Desplazamiento</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/hotkeys.py" line="48" />
      <source>Show/hide</source>
      <comment>Hotkey action label</comment>
      <translation>Mostrar/ocultar</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/hotkeys.py" line="49" />
      <source>Show or hide the upscaled overlay window.</source>
      <comment>Hotkey action description (tooltip)</comment>
      <translation>Mostrar u ocultar la ventana de escalado.</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/hotkeys.py" line="55" />
      <source>Exit</source>
      <comment>Hotkey action label</comment>
      <translation>Cerrar</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/hotkeys.py" line="56" />
      <source>Close the overlay and end the current upscaling session.</source>
      <comment>Hotkey action description (tooltip)</comment>
      <translation>Cierra la ventana de escalado y finaliza la sesión.</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/hotkeys.py" line="62" />
      <source>Take screenshot</source>
      <comment>Hotkey action label</comment>
      <translation>Capturar pantalla</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/hotkeys.py" line="63" />
      <source>Save the current upscaled output as an image.</source>
      <comment>Hotkey action description (tooltip)</comment>
      <translation>Guarda la salida escalada del modelo como una imagen.</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/hotkeys.py" line="69" />
      <source>Change model</source>
      <comment>Hotkey action label</comment>
      <translation>Cambiar modelo</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/hotkeys.py" line="70" />
      <source>Switch to the next SRCNN upscaling model.</source>
      <comment>Hotkey action description (tooltip)</comment>
      <translation>Cambia al siguiente modelo de escalado SRCNN.</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/hotkeys.py" line="76" />
      <source>Change geometry</source>
      <comment>Hotkey action label</comment>
      <translation>Cambiar geometría</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/hotkeys.py" line="77" />
      <source>Cycle through output sizing modes (fit, stretch, cover).</source>
      <comment>Hotkey action description (tooltip)</comment>
      <translation>Alterna entre las geometrías de salida (fit, stretch, cover).</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/hotkeys.py" line="83" />
      <source>Restore view</source>
      <comment>Hotkey action label</comment>
      <translation>Restaurar vista</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/hotkeys.py" line="84" />
      <source>Reset geometry, zoom and pan offsets to their initial values.</source>
      <comment>Hotkey action description (tooltip)</comment>
      <translation>Restablece la geometría, desplazamiento y zoom a sus valores iniciales.</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/hotkeys.py" line="90" />
      <source>Zoom in</source>
      <comment>Hotkey action label</comment>
      <translation>Acercar</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/hotkeys.py" line="91" />
      <source>Increase the output zoom level.</source>
      <comment>Hotkey action description (tooltip)</comment>
      <translation>Aumenta el nivel de zoom.</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/hotkeys.py" line="97" />
      <source>Zoom out</source>
      <comment>Hotkey action label</comment>
      <translation>Alejar</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/hotkeys.py" line="98" />
      <source>Decrease the output zoom level.</source>
      <comment>Hotkey action description (tooltip)</comment>
      <translation>Disminuye el nivel de zoom.</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/hotkeys.py" line="104" />
      <source>Pan up</source>
      <comment>Hotkey action label</comment>
      <translation>Hacia arriba</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/hotkeys.py" line="105" />
      <source>Move the content up.</source>
      <comment>Hotkey action description (tooltip)</comment>
      <translation>Mueve el contenido hacia arriba.</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/hotkeys.py" line="111" />
      <source>Pan down</source>
      <comment>Hotkey action label</comment>
      <translation>Hacia abajo</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/hotkeys.py" line="112" />
      <source>Move the content down.</source>
      <comment>Hotkey action description (tooltip)</comment>
      <translation>Mueve el contenido hacia abajo.</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/hotkeys.py" line="118" />
      <source>Pan left</source>
      <comment>Hotkey action label</comment>
      <translation>Hacia la izquierda</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/hotkeys.py" line="119" />
      <source>Move the content to the left.</source>
      <comment>Hotkey action description (tooltip)</comment>
      <translation>Mueve el contenido hacia la izquierda.</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/hotkeys.py" line="125" />
      <source>Pan right</source>
      <comment>Hotkey action label</comment>
      <translation>Hacia la derecha</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/hotkeys.py" line="126" />
      <source>Move the content to the right.</source>
      <comment>Hotkey action description (tooltip)</comment>
      <translation>Mueve el contenido hacia la derecha.</translation>
    </message>
  </context>
  <context>
    <name>MainWindow</name>
    <message>
      <location filename="../../overlay/overlay.py" line="79" />
      <location filename="../main.py" line="96" />
      <source>Real-Time Upscaler</source>
      <comment>Name of the application</comment>
      <translation>Escalador en Tiempo Real</translation>
    </message>
    <message>
      <location filename="../main.py" line="157" />
      <source>Enable/disable system tray</source>
      <comment>Tray toggle button</comment>
      <translation>Habilitar/Deshabilitar la bandeja del sistema</translation>
    </message>
    <message>
      <location filename="../main.py" line="169" />
      <source>About Real-Time Upscaler</source>
      <comment>About dialog button</comment>
      <translation>Acerca de Escalador en Tiempo Real</translation>
    </message>
    <message>
      <location filename="../main.py" line="515" />
      <source>Error</source>
      <comment>Error starting pipeline</comment>
      <translation>Error</translation>
    </message>
    <message>
      <location filename="../main.py" line="516" />
      <source>Could not start pipeline:
{0}</source>
      <comment>Error starting pipeline</comment>
      <translation>No se pudo iniciar el procesamiento:
{0}</translation>
    </message>
    <message>
      <location filename="../main.py" line="714" />
      <source>Save Error</source>
      <comment>Error while saving configuration</comment>
      <translation>Error al guardar</translation>
    </message>
    <message>
      <location filename="../main.py" line="715" />
      <source>Could not save:
{0}</source>
      <comment>Error while saving configuration</comment>
      <translation>No se pudo guardar:
{0}</translation>
    </message>
  </context>
  <context>
    <name>OSD messages</name>
    <message>
      <location filename="../../pipeline/controller.py" line="294" />
      <location filename="../../pipeline/pipeline.py" line="152" />
      <source>Model: {0}</source>
      <translation>Modelo: {0}</translation>
    </message>
    <message>
      <location filename="../../pipeline/controller.py" line="191" />
      <location filename="../../pipeline/pipeline.py" line="156" />
      <source>Geometry: {0}</source>
      <translation>Geometría: {0}</translation>
    </message>
    <message>
      <location filename="../../pipeline/controller.py" line="323" />
      <location filename="../../pipeline/pipeline.py" line="160" />
      <source>Zoom: {0}</source>
      <translation>Zoom: {0}</translation>
    </message>
    <message>
      <location filename="../../pipeline/controller.py" line="218" />
      <location filename="../../pipeline/pipeline.py" line="164" />
      <source>View restored</source>
      <translation>Vista restaurada</translation>
    </message>
    <message>
      <location filename="../../pipeline/controller.py" line="423" />
      <location filename="../../pipeline/pipeline.py" line="165" />
      <source>Screenshot saved</source>
      <translation>Captura guardada</translation>
    </message>
    <message>
      <location filename="../../pipeline/controller.py" line="463" />
      <location filename="../../pipeline/controller.py" line="437" />
      <location filename="../../pipeline/controller.py" line="425" />
      <location filename="../../pipeline/pipeline.py" line="166" />
      <source>Screenshot failed</source>
      <translation>Captura fallida</translation>
    </message>
  </context>
  <context>
    <name>PathPickerRow</name>
    <message>
      <location filename="../sidebars/controls/path.py" line="52" />
      <source>Select directory</source>
      <comment>Path selector placeholder</comment>
      <translation>Seleccionar un directorio</translation>
    </message>
    <message>
      <location filename="../sidebars/controls/path.py" line="64" />
      <source>Browse for directory.</source>
      <comment>Path selector placeholder</comment>
      <translation>Buscar directorio.</translation>
    </message>
    <message>
      <location filename="../sidebars/controls/path.py" line="112" />
      <source>Choose screenshot directory</source>
      <comment>Screenshot directory dialog title</comment>
      <translation>Elegir directorio de capturas de pantalla</translation>
    </message>
  </context>
  <context>
    <name>PresentationTab</name>
    <message>
      <location filename="../sidebars/tabs/presentation.py" line="27" />
      <source>Presentation</source>
      <comment>Name of a settings tab</comment>
      <translation>Presentación</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/presentation.py" line="36" />
      <source>Overlay</source>
      <comment>Settings section</comment>
      <translation>Ventana de escalado</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/presentation.py" line="38" />
      <source>Overlay mode</source>
      <comment>Label of setting (must be short)</comment>
      <translation>Modo de ventana</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/presentation.py" line="44" />
      <source>Overlay window behaviour:
• always-on-top: always visible above other windows (recommended)
• top-transparent: same as always-on-top, but click-through (mouse passes to the window below)
• fullscreen: fullscreen window without decorations
• windowed: resizable window with decorations</source>
      <comment>Description of a setting (tooltip). Do not translate 'always-on-top', 'top-transparent', 'fullscreen', 'windowed': they are internal overlay mode identifiers.</comment>
      <translation>Comportamiento de la ventana de escalado:
• 'always-on-top': siempre visible encima de otras ventanas (recomendado)
• 'top-transparent': igual que 'always-on-top', pero los clicks del mouse pasan a la ventana debajo
• 'fullscreen': ventana a pantalla completa sin decoraciones
• 'windowed': ventana redimensionable con decoraciones</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/presentation.py" line="56" />
      <source>Output geometry</source>
      <comment>Label of setting (must be short)</comment>
      <translation>Geometría de salida</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/presentation.py" line="62" />
      <source>How the upscaled content fits the overlay:
• fit: show the entire image, adding black bars if necessary
• stretch: fill the whole area, aspect ratio may be distorted
• cover: fill the whole area and crop any excess</source>
      <comment>Description of a setting (tooltip). Do not translate 'fit', 'stretch', 'cover': they are internal output geometry identifiers.</comment>
      <translation>Cómo se ajusta el contenido a la ventana de escalado:
• ajustar ('fit'): mostrar la imagen completa, añadiendo franjas negras si es necesario
• estirar ('stretch'): llenar toda el área; aunque la relación de aspecto pueda verse distorsionada
• cubrir ('cover'): llenar toda el área y recortar el exceso</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/presentation.py" line="74" />
      <source>Cursor</source>
      <comment>Settings section</comment>
      <translation>Cursor</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/presentation.py" line="76" />
      <source>Hide cursor</source>
      <comment>Label of setting (must be short)</comment>
      <translation>Esconder cursor</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/presentation.py" line="81" />
      <source>Automatically hide the mouse cursor after a period of inactivity.</source>
      <comment>Description of a setting (tooltip)</comment>
      <translation>Ocultar automáticamente el cursor del ratón tras un periodo de inactividad.</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/presentation.py" line="94" />
      <source>Hide timeout (s)</source>
      <comment>Label of setting (must be short)</comment>
      <translation>Periodo de inactividad (s)</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/presentation.py" line="102" />
      <source>Time in seconds after which the cursor disappears.
Set to 0.00 to always hide the cursor.</source>
      <comment>Description of a setting (tooltip)</comment>
      <translation>Tiempo en segundos tras el cual desaparece el cursor.
Un valor de 0.00 mantiene el cursor siempre oculto.</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/presentation.py" line="111" />
      <source>Custom cursor</source>
      <comment>Label of setting (must be short)</comment>
      <translation>Cursor personalizado</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/presentation.py" line="116" />
      <source>Display the target window's cursor in the overlay.
The cursor is only updated at startup and on window switches.</source>
      <comment>Description of a setting (tooltip)</comment>
      <translation>Muestra el cursor de la ventana objetivo en la ventana de escalado.
El cursor sólo se actualiza al inicio y al cambiar de ventana.</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/presentation.py" line="123" />
      <source>Custom size</source>
      <comment>Label of setting (must be short)</comment>
      <translation>Tamaño personalizado</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/presentation.py" line="128" />
      <source>Override the automatic cursor size.
When disabled, the cursor matches the system cursor's visible size for this display (recommended).</source>
      <comment>Description of a setting (tooltip)</comment>
      <translation>Anula el tamaño automático del cursor.
Cuando está desactivado, el cursor coincide con el tamaño visible del cursor del sistema para esta pantalla (recomendado).</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/presentation.py" line="145" />
      <source>Cursor size</source>
      <comment>Label of setting (must be short)</comment>
      <translation>Tamaño del cursor</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/presentation.py" line="152" />
      <source>Cursor size in screen points (like a font size).</source>
      <comment>Description of a setting (tooltip)</comment>
      <translation>Tamaño del cursor en puntos de pantalla (como un tamaño de fuente).</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/presentation.py" line="162" />
      <source>Crop</source>
      <comment>Settings section</comment>
      <translation>Recorte de bordes</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/presentation.py" line="164" />
      <source>Top</source>
      <comment>Crop border label</comment>
      <translation>Superior</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/presentation.py" line="171" />
      <source>Pixels to crop from the top border of the target window.</source>
      <comment>Description of a setting (tooltip)</comment>
      <translation>Píxeles a recortar desde el borde superior de la ventana de destino.</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/presentation.py" line="177" />
      <source>Bottom</source>
      <comment>Crop border label</comment>
      <translation>Inferior</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/presentation.py" line="184" />
      <source>Pixels to crop from the bottom border of the target window.</source>
      <comment>Description of a setting (tooltip)</comment>
      <translation>Píxeles a recortar desde el borde inferior de la ventana de destino.</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/presentation.py" line="190" />
      <source>Left</source>
      <comment>Crop border label</comment>
      <translation>Izquierdo</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/presentation.py" line="197" />
      <source>Pixels to crop from the left border of the target window.</source>
      <comment>Description of a setting (tooltip)</comment>
      <translation>Píxeles a recortar desde el borde izquierdo de la ventana de destino.</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/presentation.py" line="203" />
      <source>Right</source>
      <comment>Crop border label</comment>
      <translation>Derecho</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/presentation.py" line="210" />
      <source>Pixels to crop from the right border of the target window.</source>
      <comment>Description of a setting (tooltip)</comment>
      <translation>Píxeles a recortar desde el borde derecho de la ventana de destino.</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/presentation.py" line="217" />
      <source>Offset</source>
      <comment>Settings section</comment>
      <translation>Desplazamiento</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/presentation.py" line="220" />
      <source>X offset</source>
      <comment>Label of setting (must be short)</comment>
      <translation>Desplazamiento X</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/presentation.py" line="225" />
      <source>Y offset</source>
      <comment>Label of setting (must be short)</comment>
      <translation>Desplazamiento Y</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/presentation.py" line="239" />
      <source>Horizontal offset in pixels (positive moves right, negative moves left).</source>
      <comment>Description of a setting (tooltip)</comment>
      <translation>Desplazamiento horizontal en píxeles (positivo mueve a la derecha, negativo mueve a la izquierda).</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/presentation.py" line="244" />
      <source>Vertical offset in pixels (positive moves down, negative moves up).</source>
      <comment>Description of a setting (tooltip)</comment>
      <translation>Desplazamiento vertical en píxeles (positivo mueve hacia abajo, negativo mueve hacia arriba).</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/presentation.py" line="252" />
      <source>Background color</source>
      <comment>Settings section</comment>
      <translation>Color de fondo</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/presentation.py" line="256" />
      <source>Color</source>
      <comment>Label of setting (must be short)</comment>
      <translation>Color</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/presentation.py" line="261" />
      <source>Background color behind the upscaled image (letterbox bars).
Supports transparency.</source>
      <comment>Description of a setting (tooltip)</comment>
      <translation>Color de fondo detrás de la imagen escalada (franjas tipo "letterbox").
Admite transparencia.</translation>
    </message>
  </context>
  <context>
    <name>ProfileActions</name>
    <message>
      <location filename="../helpers/profiles.py" line="246" />
      <location filename="../helpers/profiles.py" line="163" />
      <location filename="../helpers/profiles.py" line="111" />
      <source>Error</source>
      <comment>Error dialog title</comment>
      <translation>Error</translation>
    </message>
    <message>
      <location filename="../helpers/profiles.py" line="114" />
      <source>Could not add profile.</source>
      <comment>Error while adding profile</comment>
      <translation>No se pudo añadir el perfil.</translation>
    </message>
    <message>
      <location filename="../helpers/profiles.py" line="166" />
      <source>Could not duplicate profile.</source>
      <comment>Error while duplicating profile</comment>
      <translation>No se pudo duplicar el perfil.</translation>
    </message>
    <message>
      <location filename="../helpers/profiles.py" line="175" />
      <source>{0} (copy)</source>
      <comment>Suggested name for a duplicated profile. {0} is the source name.</comment>
      <translation>{0} (copia)</translation>
    </message>
    <message>
      <location filename="../helpers/profiles.py" line="184" />
      <source>{0} (copy {1})</source>
      <comment>Suggested name for a duplicated profile when the plain 'copy' name is taken. {0} is the source name, {1} is a counter.</comment>
      <translation>{0} (copia {1})</translation>
    </message>
    <message>
      <location filename="../helpers/profiles.py" line="213" />
      <source>Duplicate name</source>
      <comment>Error dialog title</comment>
      <translation>Nombre duplicado</translation>
    </message>
    <message>
      <location filename="../helpers/profiles.py" line="216" />
      <source>A profile named '{0}' already exists.</source>
      <comment>Error while adding profile</comment>
      <translation>Ya existe un perfil llamado '{0}'.</translation>
    </message>
    <message>
      <location filename="../helpers/profiles.py" line="249" />
      <source>Could not edit profile.</source>
      <comment>Error while editing profile</comment>
      <translation>No se pudo editar el perfil.</translation>
    </message>
    <message>
      <location filename="../helpers/profiles.py" line="262" />
      <source>Delete profile</source>
      <comment>Dialog title</comment>
      <translation>Eliminar perfil</translation>
    </message>
    <message>
      <location filename="../helpers/profiles.py" line="267" />
      <source>Delete the profile '{0}'?</source>
      <comment>Dialog main text</comment>
      <translation>¿Eliminar el perfil '{0}'?</translation>
    </message>
    <message>
      <location filename="../helpers/profiles.py" line="274" />
      <source>This action cannot be undone.</source>
      <comment>Dialog secondary text</comment>
      <translation>Esta acción no se puede deshacer.</translation>
    </message>
    <message>
      <location filename="../helpers/profiles.py" line="282" />
      <source>Delete</source>
      <comment>Dialog button</comment>
      <translation>Eliminar</translation>
    </message>
    <message>
      <location filename="../helpers/profiles.py" line="286" />
      <source>Cancel</source>
      <comment>Dialog button</comment>
      <translation>Cancelar</translation>
    </message>
    <message>
      <location filename="../helpers/profiles.py" line="370" />
      <location filename="../helpers/profiles.py" line="346" />
      <location filename="../helpers/profiles.py" line="327" />
      <location filename="../helpers/profiles.py" line="308" />
      <source>Error</source>
      <comment>Error window title</comment>
      <translation>Error</translation>
    </message>
    <message>
      <location filename="../helpers/profiles.py" line="311" />
      <source>Could not delete profile.</source>
      <comment>Error while deleting profile</comment>
      <translation>No se pudo eliminar el perfil.</translation>
    </message>
    <message>
      <location filename="../helpers/profiles.py" line="373" />
      <location filename="../helpers/profiles.py" line="349" />
      <location filename="../helpers/profiles.py" line="330" />
      <source>Could not reorder profiles.</source>
      <comment>Error while reordering profiles</comment>
      <translation>No se pudo reordenar los perfiles.</translation>
    </message>
  </context>
  <context>
    <name>ProfileDialog</name>
    <message>
      <location filename="../dialogs/profile.py" line="68" />
      <source>New profile</source>
      <comment>Window title of the profile creator</comment>
      <translation>Nuevo perfil</translation>
    </message>
    <message>
      <location filename="../dialogs/profile.py" line="70" />
      <source>Edit profile</source>
      <comment>Window title of the profile editor</comment>
      <translation>Editar perfil</translation>
    </message>
    <message>
      <location filename="../dialogs/profile.py" line="108" />
      <source>Name</source>
      <comment>Profile dialog label of profile 'Name'</comment>
      <translation>Nombre</translation>
    </message>
    <message>
      <location filename="../dialogs/profile.py" line="114" />
      <source>Profile name</source>
      <comment>Profile name label</comment>
      <translation>Nombre de perfil</translation>
    </message>
    <message>
      <location filename="../dialogs/profile.py" line="117" />
      <source>A unique name for this profile. Required.</source>
      <comment>Tooltip of profile name text input</comment>
      <translation>Un nombre único para este perfil. Obligatorio.</translation>
    </message>
    <message>
      <location filename="../dialogs/profile.py" line="127" />
      <source>Icon</source>
      <comment>Label of Icon button</comment>
      <translation>Ícono</translation>
    </message>
    <message>
      <location filename="../dialogs/profile.py" line="173" />
      <source>Capture window</source>
      <comment>'Capture window' button</comment>
      <translation>Capturar ventana</translation>
    </message>
    <message>
      <location filename="../dialogs/profile.py" line="188" />
      <source>Fill name, icon, and match rules from a window.</source>
      <comment>Capture window tooltip</comment>
      <translation>Completa el nombre, el ícono y las reglas de coincidencia desde una ventana.</translation>
    </message>
    <message>
      <location filename="../dialogs/profile.py" line="200" />
      <source>Capture icon from window</source>
      <comment>Capture icon tooltip</comment>
      <translation>Capturar ícono desde una ventana</translation>
    </message>
    <message>
      <location filename="../dialogs/profile.py" line="206" />
      <source>Load icon from file</source>
      <comment>Load icon tooltip</comment>
      <translation>Cargar ícono desde un archivo</translation>
    </message>
    <message>
      <location filename="../dialogs/profile.py" line="212" />
      <source>Remove icon</source>
      <comment>Remove icon tooltip</comment>
      <translation>Eliminar ícono</translation>
    </message>
    <message>
      <location filename="../dialogs/profile.py" line="218" />
      <source>Match rules</source>
      <comment>Match rules group label</comment>
      <translation>Reglas de coincidencia</translation>
    </message>
    <message>
      <location filename="../dialogs/profile.py" line="220" />
      <source>All filled rules must match for the profile to apply (AND logic).
Examples:
• Match any Firefox windows wider than 1280px:
    • Title (exact): Firefox
    • Width: &gt;1280
• Match any VLC window (regardless of its size):
    • Title contains: VLC
• Match emulator windows between 720px and 1080px tall:
    • Title (regex): (Yuzu|Ryujinx).*
    • Height: 720-1080</source>
      <comment>Match rules tooltip</comment>
      <translation>Todas las reglas definidas deben cumplirse para que se aplique el perfil (lógica AND).
Ejemplos:
• Coincide con cualquier ventana de Firefox de más de 1280 px de ancho:
    • Título (exacto): Firefox
    • Ancho: &gt;1280
• Coincide con cualquier ventana de VLC (independientemente de su tamaño):
    • Título contiene: VLC
• Coincide con ventanas de emuladores de entre 720 px y 1080 px de altura:
    • Título (regex): (Yuzu|Ryujinx).*
    • Alto: 720-1080</translation>
    </message>
    <message>
      <location filename="../dialogs/profile.py" line="241" />
      <source>Title (exact):</source>
      <comment>Match rule label</comment>
      <translation>Título (exacto):</translation>
    </message>
    <message>
      <location filename="../dialogs/profile.py" line="242" />
      <source>e.g., Steam</source>
      <comment>Match rule placeholder</comment>
      <translation>ej., Steam</translation>
    </message>
    <message>
      <location filename="../dialogs/profile.py" line="244" />
      <source>Match if the window title exactly equals this text (case-insensitive).</source>
      <comment>Match rule tooltip</comment>
      <translation>Coincide si el título de la ventana es exactamente igual a este texto (sin distinguir entre mayúsculas y minúsculas).</translation>
    </message>
    <message>
      <location filename="../dialogs/profile.py" line="254" />
      <source>Title contains:</source>
      <comment>Match rule label</comment>
      <translation>Título contiene:</translation>
    </message>
    <message>
      <location filename="../dialogs/profile.py" line="255" />
      <source>e.g., VLC</source>
      <comment>Match rule placeholder</comment>
      <translation>ej., VLC</translation>
    </message>
    <message>
      <location filename="../dialogs/profile.py" line="257" />
      <source>Match if the window title contains this text (case-insensitive).</source>
      <comment>Match rule tooltip</comment>
      <translation>Coincide si el título de la ventana contiene este texto (sin distinguir entre mayúsculas y minúsculas).</translation>
    </message>
    <message>
      <location filename="../dialogs/profile.py" line="266" />
      <source>Title (regex):</source>
      <comment>Match rule label</comment>
      <translation>Título (regex):</translation>
    </message>
    <message>
      <location filename="../dialogs/profile.py" line="267" />
      <source>e.g., (Yuzu|Ryujinx).*</source>
      <comment>Match rule placeholder</comment>
      <translation>ej., (Yuzu|Ryujinx).*</translation>
    </message>
    <message>
      <location filename="../dialogs/profile.py" line="269" />
      <source>Match if the window title matches this regular expression (case-insensitive).</source>
      <comment>Match rule tooltip</comment>
      <translation>Coincide si el título de la ventana coincide con esta expresión regular (sin distinguir entre mayúsculas y minúsculas).</translation>
    </message>
    <message>
      <location filename="../dialogs/profile.py" line="280" />
      <source>Width:</source>
      <comment>Match rule label</comment>
      <translation>Ancho:</translation>
    </message>
    <message>
      <location filename="../dialogs/profile.py" line="281" />
      <source>e.g., &gt;1280</source>
      <comment>Match rule placeholder</comment>
      <translation>ej., &gt;1280</translation>
    </message>
    <message>
      <location filename="../dialogs/profile.py" line="283" />
      <source>Match if the window width satisfies this condition:
• Exact: 1920
• Comparison: &lt;800, &gt;1024, &lt;=1366, &gt;=1920
• Range: 1280-1920, 720..1080, 1024,1366</source>
      <comment>Match rule tooltip</comment>
      <translation>Coincide si el ancho de la ventana cumple esta condición:
• Exacto: 1920
• Comparación: &lt;800, &gt;1024, &lt;=1366, &gt;=1920
• Rango: 1280-1920, 720..1080, 1024,1366</translation>
    </message>
    <message>
      <location filename="../dialogs/profile.py" line="295" />
      <source>Height:</source>
      <comment>Match rule label</comment>
      <translation>Alto:</translation>
    </message>
    <message>
      <location filename="../dialogs/profile.py" line="296" />
      <source>e.g., &gt;800</source>
      <comment>Match rule placeholder</comment>
      <translation>ej., &gt;800</translation>
    </message>
    <message>
      <location filename="../dialogs/profile.py" line="298" />
      <source>Match if the window height satisfies this condition:
• Exact: 1080
• Comparison: &lt;600, &gt;900, &lt;=768, &gt;=1440
• Range: 480-1080, 600..900, 720,1024</source>
      <comment>Match rule tooltip</comment>
      <translation>Coincide si la altura de la ventana cumple esta condición:
• Exacta: 1080
• Comparación: &lt;600, &gt;900, &lt;=768, &gt;=1440
• Rango: 480-1080, 600..900, 720,1024</translation>
    </message>
    <message>
      <location filename="../dialogs/profile.py" line="310" />
      <source>Profiles let you override settings for specific windows and setups.
A profile is applied automatically when the upscaled window matches all the rules defined here, or when manually selected before upscaling.
Profiles are checked top-to-bottom: the first match wins.
Leave a rule blank to ignore that property.</source>
      <comment>Profile note</comment>
      <translation>Los perfiles permiten definir una configuración para ventanas y configuraciones específicas.
Un perfil se aplica automáticamente cuando la ventana escalada cumple todas las reglas definidas aquí, o cuando se selecciona manualmente antes del escalado.
Los perfiles se evalúan de arriba a abajo: la primera coincidencia gana.
Deja una regla en blanco para ignorar esa propiedad.</translation>
    </message>
    <message>
      <location filename="../dialogs/profile.py" line="461" />
      <source>No icon</source>
      <comment>No icon warning</comment>
      <translation>Sin ícono</translation>
    </message>
    <message>
      <location filename="../dialogs/profile.py" line="462" />
      <source>The selected window has no icon.</source>
      <comment>No icon warning</comment>
      <translation>La ventana seleccionada no tiene ícono.</translation>
    </message>
    <message>
      <location filename="../dialogs/profile.py" line="480" />
      <source>Select icon</source>
      <comment>Select icon dialog title</comment>
      <translation>Selecciona un ícono</translation>
    </message>
    <message>
      <location filename="../dialogs/profile.py" line="489" />
      <source>Invalid image</source>
      <comment>Invalid image warning</comment>
      <translation>Imagen no válida</translation>
    </message>
    <message>
      <location filename="../dialogs/profile.py" line="490" />
      <source>Could not load the selected file.</source>
      <comment>Invalid image warning</comment>
      <translation>No se pudo cargar el archivo seleccionado.</translation>
    </message>
    <message>
      <location filename="../dialogs/profile.py" line="529" />
      <source>Missing name</source>
      <comment>Warning while saving a profile without name</comment>
      <translation>Nombre faltante</translation>
    </message>
    <message>
      <location filename="../dialogs/profile.py" line="530" />
      <source>Profile name cannot be empty.</source>
      <comment>Warning while saving a profile without name</comment>
      <translation>El nombre del perfil no puede estar vacío.</translation>
    </message>
    <message>
      <location filename="../dialogs/profile.py" line="542" />
      <source>Duplicate name</source>
      <comment>Warning while saving a profile with an existing name</comment>
      <translation>Nombre duplicado</translation>
    </message>
    <message>
      <location filename="../dialogs/profile.py" line="546" />
      <source>A profile named '{0}' already exists.
Please choose a different name.</source>
      <comment>Warning while saving a profile with an existing name</comment>
      <translation>Ya existe un perfil llamado '{0}'.
Por favor, elige un nombre diferente.</translation>
    </message>
  </context>
  <context>
    <name>ProfilesSidebar</name>
    <message>
      <location filename="../sidebars/profiles.py" line="131" />
      <source>Profiles</source>
      <comment>Profiles sidebar title</comment>
      <translation>Perfiles</translation>
    </message>
    <message>
      <location filename="../sidebars/profiles.py" line="193" />
      <source>Add profile (Ctrl+N)</source>
      <comment>Profile add action tooltip</comment>
      <translation>Añadir perfil (Ctrl+N)</translation>
    </message>
    <message>
      <location filename="../sidebars/profiles.py" line="199" />
      <source>Duplicate profile (Ctrl+D)</source>
      <comment>Profile duplicate action tooltip</comment>
      <translation>Duplicar perfil (Ctrl+D)</translation>
    </message>
    <message>
      <location filename="../sidebars/profiles.py" line="206" />
      <source>Edit profile (Enter/F2)</source>
      <comment>Profile edit action tooltip</comment>
      <translation>Editar perfil (Intro/F2)</translation>
    </message>
    <message>
      <location filename="../sidebars/profiles.py" line="213" />
      <source>Delete profile (Del)</source>
      <comment>Profile delete action tooltip</comment>
      <translation>Eliminar perfil (Supr)</translation>
    </message>
    <message>
      <location filename="../sidebars/profiles.py" line="221" />
      <source>Move up (Ctrl+Shift+Up)</source>
      <comment>Profile move up action tooltip</comment>
      <translation>Mover hacia arriba (Ctrl+Mayús+Arriba)</translation>
    </message>
    <message>
      <location filename="../sidebars/profiles.py" line="228" />
      <source>Move down (Ctrl+Shift+Down)</source>
      <comment>Profile move down action tooltip</comment>
      <translation>Mover hacia abajo (Ctrl+Mayús+Abajo)</translation>
    </message>
    <message>
      <location filename="../sidebars/profiles.py" line="346" />
      <source>Global</source>
      <comment>Global entry profile name</comment>
      <translation>Global</translation>
    </message>
    <message>
      <location filename="../sidebars/profiles.py" line="352" />
      <source>When selected, the settings panel on the right edits the global configuration.</source>
      <comment>Global entry profile tooltip</comment>
      <translation>Si está seleccionado, el panel de configuración de la derecha modifica la configuración global.</translation>
    </message>
    <message>
      <location filename="../sidebars/profiles.py" line="362" />
      <source>Global settings apply to all windows.

You can create a profile to override settings for a specific window, matched by its title or size.</source>
      <comment>No profile message</comment>
      <translation>La configuración global se aplica a todas las ventanas.

Puedes crear un perfil para definir la configuración de una ventana específica, coincidiendo por su título o tamaño.</translation>
    </message>
    <message>
      <location filename="../sidebars/profiles.py" line="410" />
      <source>When selected, the settings panel on the right edits the settings overrides for '{0}'.</source>
      <comment>Profile selected tooltip</comment>
      <translation>Si está seleccionado, el panel de configuración de la derecha define la configuración específica para '{0}'.</translation>
    </message>
  </context>
  <context>
    <name>ScalingTab</name>
    <message>
      <location filename="../sidebars/tabs/scaler.py" line="31" />
      <source>Aperture grille</source>
      <comment>Label of a mask type, must match with the tooltip.</comment>
      <translation>Rejilla de apertura</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/scaler.py" line="34" />
      <source>Slot mask</source>
      <comment>Label of a mask type, must match with the tooltip.</comment>
      <translation>Máscara de ranuras</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/scaler.py" line="37" />
      <source>Shadow mask</source>
      <comment>Label of a mask type, must match with the tooltip.</comment>
      <translation>Máscara de sombra</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/scaler.py" line="43" />
      <source>Scaling</source>
      <comment>Name of a settings tab</comment>
      <translation>Escalado</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/scaler.py" line="52" />
      <source>Sampler algorithm</source>
      <comment>Settings section</comment>
      <translation>Algoritmo de muestreo</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/scaler.py" line="54" />
      <source>Upsampler</source>
      <comment>Label of setting (must be short)</comment>
      <translation>Sobremuestrador</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/scaler.py" line="60" />
      <source>Applied after SRCNN upscaling to reach the target output size (for example, 1440p → 4K).
• Lanczos-2 — sharp, best for 2D art and text (recommended)
• AMD FSR 1.0 — fast, best for 3D but may introduce artifacts on fine details
• NVIDIA Image Scaling — oversharpens and introduces ringing, not recommended
• CRT — CRT emulation with barrel distortion, scanlines, and an aperture grille</source>
      <comment>Description of a setting (tooltip). Do not translate the filter names (Lanczos-2, FSR, NIS, CRT).</comment>
      <translation>Se aplica después del escalado SRCNN para alcanzar el tamaño de salida objetivo (por ejemplo, 1440p → 4K).
• Lanczos-2 — nítido, ideal para arte 2D y texto (recomendado)
• AMD FSR 1.0 — rápido, ideal para 3D, aunque puede generar artefactos en detalles finos
• NVIDIA Image Scaling — aplica un contraste excesivo y provoca un efecto de halo (ringing), no recomendado
• CRT — emulación CRT con distorsión de barril, scanlines y rejilla de apertura</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/scaler.py" line="71" />
      <source>Downsampler</source>
      <comment>Label of setting (must be short)</comment>
      <translation>Submuestrador</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/scaler.py" line="79" />
      <source>Applied after SRCNN upscaling to reduce the image to the target output size (e.g., 1440p → 1080p).
• Catmull-Rom (bicubic) — sharp and fast, excellent tradeoff for most cases (recommended)
• Adaptive Lanczos — slower, best overall quality, handles extreme downscaling well
• CRT — CRT emulation. Aliasing may appear when downscaling significantly</source>
      <comment>Description of a setting (tooltip). Do not translate the filter names (Catmull-Rom, Adaptive Lanczos, CRT).</comment>
      <translation>Se aplica después del escalado SRCNN para reducir la imagen al tamaño de salida objetivo (por ejemplo, 1440p → 1080p).
• Catmull-Rom (bicúbica) — nítido y rápido, excelente equilibrio para la mayoría de los casos (recomendado)
• Adaptive Lanczos — más lento, pero con una mejor calidad en general, es ideal para submuestreos extremos
• CRT — emulación CRT. Puede aparecer aliasing al submuestrear de forma significativa</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/scaler.py" line="90" />
      <source>Sampler options</source>
      <comment>Settings section</comment>
      <translation>Opciones de muestreo</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/scaler.py" line="92" />
      <source>Blur</source>
      <comment>Label of setting (must be short)</comment>
      <translation>Desenfoque</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/scaler.py" line="100" />
      <source>Kernel width (blur factor) for Lanczos and Catmull-Rom.
Lower values are sharper but may ring, while higher values are smoother.
Recommended range: 0.8 - 1.2.</source>
      <comment>Description of a setting (tooltip)</comment>
      <translation>Ancho del núcleo (factor de desenfoque) para Lanczos y Catmull-Rom.
Los valores más bajos producen mayor nitidez, pero pueden generar artefactos, mientras que valores más altos producen mayor suavidad.
Rango recomendado: 0.8 - 1.2.</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/scaler.py" line="108" />
      <source>Antiring strength</source>
      <comment>Label of setting (must be short)</comment>
      <translation>Intensidad de anti-ringing</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/scaler.py" line="116" />
      <source>Anti-ringing strength for Adaptive Lanczos and Catmull-Rom.
Lower values preserve more detail but may allow ringing.
Recommended range: 0.7 - 1.0.</source>
      <comment>Description of a setting (tooltip)</comment>
      <translation>Intensidad de la reducción de anillos (anti-ringing) para Adaptive Lanczos y Catmull-Rom.
Los valores más bajos conservan más detalle, pero pueden permitir la aparición de anillos.
Rango recomendado: 0.7 - 1.0.</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/scaler.py" line="125" />
      <source>Lanczos options</source>
      <comment>Settings section</comment>
      <translation>Opciones de Lanczos</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/scaler.py" line="127" />
      <source>Tight antiring</source>
      <comment>Label of setting (must be short)</comment>
      <translation>Anti-ringing estricto</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/scaler.py" line="132" />
      <source>Use only the central 2x2 area for anti-ringing.
Keeps thin text and line art sharp. Turn off if you see ringing on high-contrast edges.</source>
      <comment>Description of a setting (tooltip)</comment>
      <translation>Usa solo el área central de 2x2 para la reducción de anillos.
Mantiene nítidos el texto fino y el arte lineal. Desactívalo si ves anillos en los bordes de alto contraste.</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/scaler.py" line="139" />
      <source>Override Lanczos radius</source>
      <comment>Label of setting (must be short)</comment>
      <translation>Forzar el radio de Lanczos</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/scaler.py" line="144" />
      <source>Force a specific Lanczos kernel radius instead of automatic selection.
When off, the radius is chosen automatically (2 for upscaling, variable for downscaling).</source>
      <comment>Description of a setting (tooltip)</comment>
      <translation>Fuerza un radio de núcleo Lanczos específico en lugar de la selección automática.
Cuando está desactivado, el radio se elige automáticamente (2 para el escalado, variable para el submuestreo).</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/scaler.py" line="151" />
      <source>Radius</source>
      <comment>Label of setting (must be short)</comment>
      <translation>Radio</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/scaler.py" line="162" />
      <source>Lanczos kernel radius (2 = standard Lanczos2, 3 = sharper 6-tap).
Higher radii reduce aliasing but increase GPU load.</source>
      <comment>Description of a setting (tooltip)</comment>
      <translation>Radio del núcleo Lanczos (2 = Lanczos2 estándar, 3 = 6-tap más nítido).
Los radios más altos reducen el aliasing, pero aumentan la carga de la GPU.</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/scaler.py" line="170" />
      <source>CRT options</source>
      <comment>Settings section</comment>
      <translation>Opciones de CRT</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/scaler.py" line="173" />
      <source>Curvature</source>
      <comment>Label of setting (must be short)</comment>
      <translation>Curvatura</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/scaler.py" line="181" />
      <source>How strongly the image bulges outward, mimicking the curved glass of a CRT tube.
Lower values stay flat, while higher values curve like an arcade cabinet.</source>
      <comment>Description of a setting (tooltip)</comment>
      <translation>Qué tanto se abomba la imagen hacia afuera, imitando el vidrio curvo de un tubo CRT.
Los valores más bajos mantienen la imagen plana, mientras que los más altos la curvan como una máquina arcade.</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/scaler.py" line="188" />
      <source>Corner size</source>
      <comment>Label of setting (must be short)</comment>
      <translation>Tamaño de esquinas</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/scaler.py" line="196" />
      <source>How rounded the screen corners appear.
Lower values keep the edges squared, while higher values make the rounding more visible.</source>
      <comment>Description of a setting (tooltip)</comment>
      <translation>Qué tan redondeadas se ven las esquinas de la pantalla.
Los valores más bajos mantienen los bordes cuadrados, mientras que los más altos hacen el redondeo más visible.</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/scaler.py" line="203" />
      <source>Corner smoothness</source>
      <comment>Label of setting (must be short)</comment>
      <translation>Suavidad de esquinas</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/scaler.py" line="210" />
      <source>How gradual the corner fade into the background is.
Lower values soften the transition considerably, while higher values push it to a hard edge.</source>
      <comment>Description of a setting (tooltip)</comment>
      <translation>Qué tan gradual es el desvanecimiento de la esquina hacia el fondo.
Los valores más bajos suavizan considerablemente la transición, mientras que los más altos la llevan a un borde duro.</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/scaler.py" line="217" />
      <source>Scanline weight</source>
      <comment>Label of setting (must be short)</comment>
      <translation>Peso de scanlines</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/scaler.py" line="225" />
      <source>How dark the horizontal scanline gaps appear.
Lower values add a subtle texture, while higher values produce heavy bands.</source>
      <comment>Description of a setting (tooltip)</comment>
      <translation>Qué tan oscuros se ven los espacios entre las scanlines horizontales.
Los valores más bajos añaden una textura sutil, mientras que los más altos producen bandas gruesas.</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/scaler.py" line="232" />
      <source>Scanline period</source>
      <comment>Label of setting (must be short)</comment>
      <translation>Periodo de scanlines</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/scaler.py" line="240" />
      <source>How thick the scanlines appear.
Lower values give fine lines, while higher values look coarser.</source>
      <comment>Description of a setting (tooltip)</comment>
      <translation>Qué tan gruesas se ven las scanlines.
Los valores más bajos producen líneas finas, mientras que los más altos las vuelven más gruesas.</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/scaler.py" line="247" />
      <source>Scanline sharpness</source>
      <comment>Label of setting (must be short)</comment>
      <translation>Nitidez de scanlines</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/scaler.py" line="255" />
      <source>How crisp the scanlines look.
Lower values give a soft glow, while higher values tighten the beam into sharp lines.</source>
      <comment>Description of a setting (tooltip)</comment>
      <translation>Qué tan nítidas se ven las scanlines.
Los valores más bajos producen un resplandor suave, mientras que los más altos estrechan el haz en líneas definidas.</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/scaler.py" line="262" />
      <source>Mask type</source>
      <comment>Label of setting (must be short)</comment>
      <translation>Tipo de máscara</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/scaler.py" line="270" />
      <source>The phosphor pattern that produces the color stripes.
• Aperture grille is sharp and studio-like
• Slot mask is staggered like a consumer TV
• Shadow mask uses a diagonal dot pattern like a PC monitor</source>
      <comment>Description of a setting (tooltip)</comment>
      <translation>El patrón de fósforo que produce las franjas de color.
• La rejilla de apertura es nítida y de estudio
• La máscara de ranuras está escalonada como un televisor de consumo
• La máscara de sombra usa un patrón diagonal de puntos como un monitor de PC.</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/scaler.py" line="279" />
      <source>Mask strength</source>
      <comment>Label of setting (must be short)</comment>
      <translation>Intensidad de la máscara</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/scaler.py" line="287" />
      <source>How visible the RGB phosphor pattern is over darker areas.
Lower values are nearly imperceptible, while higher values make the color striping obvious.</source>
      <comment>Description of a setting (tooltip)</comment>
      <translation>Qué tan visible es el patron de fósforo RGB sobre las zonas más oscuras.
Los valores más bajos son casi imperceptibles, mientras que los más altos hacen obvio el rayado de color.</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/scaler.py" line="294" />
      <source>Edge falloff</source>
      <comment>Label of setting (must be short)</comment>
      <translation>Caída en los bordes</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/scaler.py" line="302" />
      <source>How much dimmer the edges of the screen appear compared to the center.
Lower values keep the brightness even, while higher values darken the edges like a real CRT tube.</source>
      <comment>Description of a setting (tooltip)</comment>
      <translation>Qué tanto más oscuros se ven los bordes de la pantalla en comparación con el centro.
Los valores más bajos mantienen el brillo uniforme, mientras que los más altos oscurecen los bordes como un tubo CRT real.</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/scaler.py" line="309" />
      <source>Focus falloff</source>
      <comment>Label of setting (must be short)</comment>
      <translation>Caída de enfoque</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/scaler.py" line="317" />
      <source>How much softer the scanlines look near the corners.
Lower values keep them sharp everywhere, while higher values blur the edges like a real CRT beam losing focus at distance.</source>
      <comment>Description of a setting (tooltip)</comment>
      <translation>Qué tan suaves se ven las scanlines cerca de las esquinas.
Los valores más bajos las mantienen nítidas en todas partes, mientras que los más altos difuminan los bordes como un haz CRT real que pierde el enfoque con la distancia.</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/scaler.py" line="324" />
      <source>Halation strength</source>
      <comment>Label of setting (must be short)</comment>
      <translation>Intensidad de halación</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/scaler.py" line="332" />
      <source>How much bright phosphors bleed into the dark gaps between scanlines.
Lower values keep the gaps distinct, while higher values fill them where the content is bright, mimicking the glow of a real CRT.</source>
      <comment>Description of a setting (tooltip)</comment>
      <translation>Cuánto sangran los fósforos brillantes hacia los espacios oscuros entre scanlines.
Los valores más bajos mantienen los espacios definidos, mientras que los más altos los rellenan donde el contenido es brillante, imitando el resplandor de un CRT real.</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/scaler.py" line="339" />
      <source>Halation threshold</source>
      <comment>Label of setting (must be short)</comment>
      <translation>Umbral de halación</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/scaler.py" line="347" />
      <source>How bright a pixel must be before halation kicks in.
Lower values let dimmer content glow, while higher values restrict the effect to bright highlights and text.</source>
      <comment>Description of a setting (tooltip)</comment>
      <translation>Qué tan brillante debe ser un píxel para que se active la halación.
Los valores más bajos permiten que el contenido tenue brille, mientras que los más altos restringen el efecto a las luces más brillantes y al texto.</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/scaler.py" line="354" />
      <source>Brightness boost</source>
      <comment>Label of setting (must be short)</comment>
      <translation>Aumento de brillo</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/scaler.py" line="362" />
      <source>Compensates for the brightness lost to scanlines and the mask.
Lower values leave the image darker, while higher values brighten it back up, though they may clip highlights.</source>
      <comment>Description of a setting (tooltip)</comment>
      <translation>Compensa el brillo perdido por las scanlines y la máscara.
Los valores más bajos dejan la imagen más oscura, mientras que los más altos la vuelven a iluminar, aunque pueden recortar las luces altas.</translation>
    </message>
  </context>
  <context>
    <name>SettingsSidebar</name>
    <message>
      <location filename="../sidebars/settings.py" line="81" />
      <source>General</source>
      <comment>Name of a settings tab</comment>
      <translation>General</translation>
    </message>
    <message>
      <location filename="../sidebars/settings.py" line="86" />
      <source>Scaling</source>
      <comment>Name of a settings tab</comment>
      <translation>Escalado</translation>
    </message>
    <message>
      <location filename="../sidebars/settings.py" line="91" />
      <source>Display</source>
      <comment>Name of a settings tab</comment>
      <translation>Pantalla</translation>
    </message>
    <message>
      <location filename="../sidebars/settings.py" line="96" />
      <source>Presentation</source>
      <comment>Name of a settings tab</comment>
      <translation>Presentación</translation>
    </message>
    <message>
      <location filename="../sidebars/settings.py" line="101" />
      <source>Effects</source>
      <comment>Name of a settings tab</comment>
      <translation>Efectos</translation>
    </message>
    <message>
      <location filename="../sidebars/settings.py" line="106" />
      <source>Advanced</source>
      <comment>Name of a settings tab</comment>
      <translation>Avanzado</translation>
    </message>
    <message>
      <location filename="../sidebars/settings.py" line="111" />
      <source>Extras</source>
      <comment>Name of a settings tab</comment>
      <translation>Extras</translation>
    </message>
    <message>
      <location filename="../sidebars/settings.py" line="116" />
      <source>Hotkeys</source>
      <comment>Name of a settings tab</comment>
      <translation>Teclas de acceso rápido</translation>
    </message>
    <message>
      <location filename="../sidebars/settings.py" line="126" />
      <source>GUI Style</source>
      <comment>Name of a settings tab</comment>
      <translation>Estilo de la interfaz</translation>
    </message>
    <message>
      <location filename="../sidebars/settings.py" line="407" />
      <location filename="../sidebars/settings.py" line="265" />
      <source>Save profile</source>
      <comment>Save button</comment>
      <translation>Guardar perfil</translation>
    </message>
    <message>
      <location filename="../sidebars/settings.py" line="409" />
      <location filename="../sidebars/settings.py" line="267" />
      <source>Save</source>
      <comment>Save button</comment>
      <translation>Guardar</translation>
    </message>
    <message>
      <location filename="../sidebars/settings.py" line="411" />
      <location filename="../sidebars/settings.py" line="277" />
      <source>Reset</source>
      <comment>Reset button</comment>
      <translation>Restablecer</translation>
    </message>
    <message>
      <location filename="../sidebars/settings.py" line="287" />
      <source>Revert this tab</source>
      <comment>Reset menu</comment>
      <translation>Revertir esta pestaña</translation>
    </message>
    <message>
      <location filename="../sidebars/settings.py" line="290" />
      <source>Clear this tab profile overrides</source>
      <comment>Reset menu</comment>
      <translation>Borrar los cambios del perfil en esta pestaña</translation>
    </message>
    <message>
      <location filename="../sidebars/settings.py" line="292" />
      <source>Restore this tab defaults</source>
      <comment>Reset menu</comment>
      <translation>Restaurar los valores predeterminados de esta pestaña</translation>
    </message>
    <message>
      <location filename="../sidebars/settings.py" line="296" />
      <source>Clear all profile overrides</source>
      <comment>Reset menu</comment>
      <translation>Borrar todas los cambios del perfil</translation>
    </message>
    <message>
      <location filename="../sidebars/settings.py" line="319" />
      <location filename="../sidebars/settings.py" line="298" />
      <source>Restore all to system defaults</source>
      <comment>Reset menu</comment>
      <translation>Restaurar todo a los valores del sistema</translation>
    </message>
    <message>
      <location filename="../sidebars/settings.py" line="308" />
      <source>Restore saved palette</source>
      <comment>Reset menu</comment>
      <translation>Restaurar la paleta guardada</translation>
    </message>
    <message>
      <location filename="../sidebars/settings.py" line="312" />
      <source>Restore saved interface</source>
      <comment>Reset menu</comment>
      <translation>Restaurar la interfaz guardada</translation>
    </message>
    <message>
      <location filename="../sidebars/settings.py" line="315" />
      <source>Restore default interface</source>
      <comment>Reset menu</comment>
      <translation>Restaurar la interfaz predeterminada</translation>
    </message>
    <message>
      <location filename="../sidebars/settings.py" line="401" />
      <source>Apply style</source>
      <comment>Apply button</comment>
      <translation>Aplicar estilo</translation>
    </message>
    <message>
      <location filename="../sidebars/settings.py" line="402" />
      <source>Reset style</source>
      <comment>Reset button</comment>
      <translation>Restablecer estilo</translation>
    </message>
  </context>
  <context>
    <name>StyleTab</name>
    <message>
      <location filename="../sidebars/tabs/style.py" line="104" />
      <source>GUI Style</source>
      <comment>Name of a settings tab</comment>
      <translation>Estilo de la interfaz</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/style.py" line="117" />
      <source>Background &amp; surfaces</source>
      <comment>Settings section</comment>
      <translation>Fondo y superficies</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/style.py" line="121" />
      <source>Primary background</source>
      <comment>Label of setting (must be short)</comment>
      <translation>Fondo principal</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/style.py" line="124" />
      <source>Main background color of the application window and dialogs.</source>
      <comment>Description of a setting (tooltip)</comment>
      <translation>Color de fondo principal de la ventana de la aplicación y los diálogos.</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/style.py" line="131" />
      <source>Input background</source>
      <comment>Label of setting (must be short)</comment>
      <translation>Fondo de entrada</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/style.py" line="132" />
      <source>Background color of text fields, combo boxes, and editable areas.</source>
      <comment>Description of a setting (tooltip)</comment>
      <translation>Color de fondo de los campos de texto, cuadros combinados y áreas editables.</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/style.py" line="139" />
      <source>Input background (hover)</source>
      <comment>Label of setting (must be short)</comment>
      <translation>Fondo de entrada (hover)</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/style.py" line="143" />
      <source>Background color when the mouse hovers over an input field.</source>
      <comment>Description of a setting (tooltip)</comment>
      <translation>Color de fondo cuando el ratón pasa por encima de un campo de entrada.</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/style.py" line="150" />
      <source>Input background (disabled)</source>
      <comment>Label of setting (must be short)</comment>
      <translation>Fondo de entrada (deshabilitado)</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/style.py" line="154" />
      <source>Background color for disabled (greyed-out) input fields.</source>
      <comment>Description of a setting (tooltip)</comment>
      <translation>Color de fondo para los campos de entrada deshabilitados (atenuados).</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/style.py" line="161" />
      <source>Button background</source>
      <comment>Label of setting (must be short)</comment>
      <translation>Fondo de botones</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/style.py" line="164" />
      <source>Background color of buttons.</source>
      <comment>Description of a setting (tooltip)</comment>
      <translation>Color de fondo de los botones.</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/style.py" line="171" />
      <source>Button background (hover)</source>
      <comment>Label of setting (must be short)</comment>
      <translation>Fondo de botones (hover)</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/style.py" line="175" />
      <source>Background color of a button when the mouse hovers over it.</source>
      <comment>Description of a setting (tooltip)</comment>
      <translation>Color de fondo de un botón al pasar el ratón por encima.</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/style.py" line="182" />
      <source>Caption background</source>
      <comment>Label of setting (must be short)</comment>
      <translation>Fondo de rótulo</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/style.py" line="185" />
      <source>Semi-transparent background color of the central grid window titles.</source>
      <comment>Description of a setting (tooltip)</comment>
      <translation>Color de fondo semitransparente de los títulos de las ventanas de la cuadrícula central.</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/style.py" line="193" />
      <source>Text &amp; icons</source>
      <comment>Settings section</comment>
      <translation>Texto e íconos</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/style.py" line="197" />
      <source>Primary text</source>
      <comment>Label of setting (must be short)</comment>
      <translation>Texto principal</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/style.py" line="198" />
      <source>Text color of body text and labels.</source>
      <comment>Description of a setting (tooltip)</comment>
      <translation>Color del texto del cuerpo y las etiquetas.</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/style.py" line="205" />
      <source>Primary text (hover)</source>
      <comment>Label of setting (must be short)</comment>
      <translation>Texto principal (hover)</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/style.py" line="208" />
      <source>Text color when the mouse hovers over clickable items.</source>
      <comment>Description of a setting (tooltip)</comment>
      <translation>Color del texto cuando el ratón pasa por encima de elementos clicables.</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/style.py" line="215" />
      <source>Secondary text</source>
      <comment>Label of setting (must be short)</comment>
      <translation>Texto secundario</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/style.py" line="216" />
      <source>Text color for secondary information, captions, and section headers.</source>
      <comment>Description of a setting (tooltip)</comment>
      <translation>Color del texto para información secundaria, rótulos y encabezados de sección.</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/style.py" line="223" />
      <source>Icon fill</source>
      <comment>Label of setting (must be short)</comment>
      <translation>Relleno de ícono</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/style.py" line="224" />
      <source>Fill color of sidebar and toolbar icons.</source>
      <comment>Description of a setting (tooltip)</comment>
      <translation>Color de relleno de los íconos de la barra lateral y la barra de herramientas.</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/style.py" line="232" />
      <source>Borders &amp; separators</source>
      <comment>Settings section</comment>
      <translation>Bordes y separadores</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/style.py" line="236" />
      <source>Border</source>
      <comment>Label of setting (must be short)</comment>
      <translation>Borde</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/style.py" line="237" />
      <source>Border color for input fields, buttons, and panels.</source>
      <comment>Description of a setting (tooltip)</comment>
      <translation>Color del borde de los campos de entrada, botones y paneles.</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/style.py" line="244" />
      <source>Border (hover)</source>
      <comment>Label of setting (must be short)</comment>
      <translation>Borde (hover)</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/style.py" line="245" />
      <source>Border color when hovering over interactive elements.</source>
      <comment>Description of a setting (tooltip)</comment>
      <translation>Color del borde al pasar el ratón por encima de elementos interactivos.</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/style.py" line="253" />
      <source>Controls &amp; highlights</source>
      <comment>Settings section</comment>
      <translation>Controles y resaltados</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/style.py" line="257" />
      <source>Accent</source>
      <comment>Label of setting (must be short)</comment>
      <translation>Acento</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/style.py" line="258" />
      <source>Primary accent color for checkboxes, sliders and other interactive controls.</source>
      <comment>Description of a setting (tooltip)</comment>
      <translation>Color de acento principal para las casillas de verificación, los deslizadores y otros controles interactivos.</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/style.py" line="265" />
      <source>Accent (hover)</source>
      <comment>Label of setting (must be short)</comment>
      <translation>Acento (hover)</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/style.py" line="266" />
      <source>Accent color when the mouse hovers over an interactive control.</source>
      <comment>Description of a setting (tooltip)</comment>
      <translation>Color de acento cuando el ratón pasa por encima de un control interactivo.</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/style.py" line="273" />
      <source>Reset button</source>
      <comment>Label of setting (must be short)</comment>
      <translation>Botón de restablecer</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/style.py" line="274" />
      <source>Background color of the 'Reset' button.</source>
      <comment>Description of a setting (tooltip)</comment>
      <translation>Color de fondo del botón 'Restablecer'.</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/style.py" line="281" />
      <source>Reset button (hover)</source>
      <comment>Label of setting (must be short)</comment>
      <translation>Botón de restablecer (hover)</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/style.py" line="284" />
      <source>'Reset' button background color on hover.</source>
      <comment>Description of a setting (tooltip)</comment>
      <translation>Color de fondo del botón 'Restablecer' al pasar el ratón.</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/style.py" line="291" />
      <source>Handle</source>
      <comment>Label of setting (must be short)</comment>
      <translation>Tirador</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/style.py" line="292" />
      <source>Fill color of scrollbar handles and other small controls.</source>
      <comment>Description of a setting (tooltip)</comment>
      <translation>Color de relleno de los tiradores de las barras de desplazamiento y otros controles pequeños.</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/style.py" line="299" />
      <source>Handle (hover)</source>
      <comment>Label of setting (must be short)</comment>
      <translation>Tirador (hover)</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/style.py" line="300" />
      <source>Fill color of scrollbar handles when hovered.</source>
      <comment>Description of a setting (tooltip)</comment>
      <translation>Color de relleno de los tiradores de las barras de desplazamiento al pasar el ratón.</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/style.py" line="316" />
      <source>Interface</source>
      <comment>Settings section</comment>
      <translation>Interfaz</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/style.py" line="318" />
      <source>Zoom (%)</source>
      <comment>Label of setting (must be short)</comment>
      <translation>Zoom (%)</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/style.py" line="324" />
      <source>Scales the entire interface.</source>
      <comment>Description of a setting (tooltip)</comment>
      <translation>Escala toda la interfaz.</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/style.py" line="330" />
      <source>Font scale (%)</source>
      <comment>Label of setting (must be short)</comment>
      <translation>Escala de fuente (%)</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/style.py" line="336" />
      <source>Multiplies every text size in the interface.
Unlike zoom, this affects only fonts, not layout.</source>
      <comment>Description of a setting (tooltip)</comment>
      <translation>Multiplica todos los tamaños de texto de la interfaz.
A diferencia del zoom, solo afecta a las fuentes, no al diseño.</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/style.py" line="343" />
      <source>Font family</source>
      <comment>Label of setting (must be short)</comment>
      <translation>Familia de fuentes</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/style.py" line="348" />
      <source>Font used across the entire interface.</source>
      <comment>Description of a setting (tooltip)</comment>
      <translation>Fuente utilizada en toda la interfaz.</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/style.py" line="355" />
      <source>Palette</source>
      <comment>Settings section</comment>
      <translation>Paleta</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/style.py" line="357" />
      <source>Preset</source>
      <comment>Label of setting (must be short)</comment>
      <translation>Preajuste</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/style.py" line="361" />
      <source>Select a pre-built color scheme for the GUI.</source>
      <comment>Description of a setting (tooltip). Preset names are not translated.</comment>
      <translation>Selecciona un esquema de color predefinido para la interfaz.</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/style.py" line="387" />
      <source>Sidebars</source>
      <comment>Settings section</comment>
      <translation>Barras laterales</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/style.py" line="389" />
      <source>Profiles sidebar width</source>
      <comment>Label of setting (must be short)</comment>
      <translation>Ancho de perfiles</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/style.py" line="395" />
      <source>Width in pixels of the left profiles sidebar.</source>
      <comment>Description of a setting (tooltip)</comment>
      <translation>Ancho en píxeles de la barra lateral izquierda de perfiles.</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/style.py" line="401" />
      <source>Settings sidebar width</source>
      <comment>Label of setting (must be short)</comment>
      <translation>Ancho de configuración</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/style.py" line="407" />
      <source>Width in pixels of the right settings sidebar.</source>
      <comment>Description of a setting (tooltip)</comment>
      <translation>Ancho en píxeles de la barra lateral derecha de configuración.</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/style.py" line="414" />
      <source>Window Grid</source>
      <comment>Settings section</comment>
      <translation>Cuadrícula de ventanas</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/style.py" line="416" />
      <source>Columns</source>
      <comment>Label of setting (must be short)</comment>
      <translation>Columnas</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/style.py" line="422" />
      <source>Number of window preview tiles per row.</source>
      <comment>Description of a setting (tooltip)</comment>
      <translation>Número de vistas previas de ventanas por fila.</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/style.py" line="428" />
      <source>Aspect ratio</source>
      <comment>Label of setting (must be short)</comment>
      <translation>Relación de aspecto</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/style.py" line="433" />
      <source>Shape of each window preview tile.</source>
      <comment>Description of a setting (tooltip)</comment>
      <translation>Forma de cada vista previa de ventana.</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/style.py" line="439" />
      <source>Show window title</source>
      <comment>Label of setting (must be short)</comment>
      <translation>Mostrar título de la ventana</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/style.py" line="443" />
      <source>Display the window title on each tile.
When hidden, the title appears as a tooltip on hover.</source>
      <comment>Description of a setting (tooltip)</comment>
      <translation>Muestra el título de la ventana en cada vista previa.
Cuando está oculto, el título aparece en un tooltip al pasar el ratón.</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/style.py" line="450" />
      <source>Show profile indicator</source>
      <comment>Label of setting (must be short)</comment>
      <translation>Mostrar indicador de perfil</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/style.py" line="454" />
      <source>Display a small badge on tiles whose window matches a profile.
Only shown when no profile is manually selected (Global).</source>
      <comment>Description of a setting (tooltip)</comment>
      <translation>Muestra una pequeña insignia en las vistas previas cuya ventana coincide con un perfil.
Solo se muestra cuando no hay ningún perfil seleccionado manualmente (Global).</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/style.py" line="462" />
      <source>Performance</source>
      <comment>Settings section</comment>
      <translation>Rendimiento</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/style.py" line="464" />
      <source>Refresh (ms)</source>
      <comment>Label of setting (must be short)</comment>
      <translation>Actualización (ms)</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/style.py" line="470" />
      <source>How often the window list is rescanned for new or closed windows.
Lower values are more responsive but use more CPU.</source>
      <comment>Description of a setting (tooltip)</comment>
      <translation>Con qué frecuencia se vuelve a examinar la lista de ventanas en busca de ventanas nuevas o cerradas.
Los valores más bajos responden más rápido, pero consumen más CPU.</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/style.py" line="477" />
      <source>Preview (ms)</source>
      <comment>Label of setting (must be short)</comment>
      <translation>Vista previa (ms)</translation>
    </message>
    <message>
      <location filename="../sidebars/tabs/style.py" line="483" />
      <source>How often each tile's live preview is refreshed.
Lower values result in smoother previews but use more CPU.</source>
      <comment>Description of a setting (tooltip)</comment>
      <translation>Con qué frecuencia se actualiza la vista previa en vivo de cada ventana.
Los valores más bajos producen vistas previas más fluidas, pero consumen más CPU.</translation>
    </message>
  </context>
  <context>
    <name>TrayController</name>
    <message>
      <location filename="../helpers/tray.py" line="409" />
      <location filename="../helpers/tray.py" line="73" />
      <source>Real-Time Upscaler</source>
      <comment>Name of the application</comment>
      <translation>Escalador en Tiempo Real</translation>
    </message>
    <message>
      <location filename="../helpers/tray.py" line="219" />
      <source>Unknown</source>
      <comment>Fallback if no window title was found</comment>
      <translation>Desconocido</translation>
    </message>
    <message>
      <location filename="../helpers/tray.py" line="236" />
      <source>Stop</source>
      <comment>Stop action for tray icon menu</comment>
      <translation>Detener</translation>
    </message>
    <message>
      <location filename="../helpers/tray.py" line="250" />
      <source>Hide</source>
      <comment>Hide action for tray icon menu</comment>
      <translation>Esconder</translation>
    </message>
    <message>
      <location filename="../helpers/tray.py" line="254" />
      <source>Show</source>
      <comment>Show action for tray icon menu</comment>
      <translation>Mostrar</translation>
    </message>
    <message>
      <location filename="../helpers/tray.py" line="274" />
      <source>Daemon mode</source>
      <comment>Daemon mode toggle for tray icon menu</comment>
      <translation>Modo daemon</translation>
    </message>
    <message>
      <location filename="../helpers/tray.py" line="288" />
      <source>Close to tray</source>
      <comment>Tray menu option</comment>
      <translation>Cerrar a la bandeja</translation>
    </message>
    <message>
      <location filename="../helpers/tray.py" line="297" />
      <source>Minimize to tray</source>
      <comment>Tray menu option</comment>
      <translation>Minimizar a la bandeja</translation>
    </message>
    <message>
      <location filename="../helpers/tray.py" line="306" />
      <source>Start hidden</source>
      <comment>Tray menu option</comment>
      <translation>Empezar oculto</translation>
    </message>
    <message>
      <location filename="../helpers/tray.py" line="317" />
      <source>Keep running after exit</source>
      <comment>Tray menu option</comment>
      <translation>Seguir ejecutándose tras salir</translation>
    </message>
    <message>
      <location filename="../helpers/tray.py" line="334" />
      <source>Exit</source>
      <translation>Salir</translation>
    </message>
    <message>
      <location filename="../helpers/tray.py" line="396" />
      <source>Upscaling: '{0}'.
Use Stop from the tray menu to return.</source>
      <comment>Tray message if a window was already being upscaled. {0} is the window title placeholder.</comment>
      <translation>Escalando: '{0}'.
Utiliza «Detener» en el menú de la bandeja para volver.</translation>
    </message>
    <message>
      <location filename="../helpers/tray.py" line="402" />
      <source>Upscaling in progress.
Use Stop from the tray menu to return.</source>
      <comment>Tray message if a window was already being upscaled and no window title was available to show.</comment>
      <translation>Escalado en curso.
Utiliza «Detener» en el menú de la bandeja para volver.</translation>
    </message>
  </context>
  <context>
    <name>WindowGridManager</name>
    <message>
      <location filename="../helpers/grid.py" line="128" />
      <source>Error</source>
      <comment>Error warning while enumerating windows</comment>
      <translation>Error</translation>
    </message>
    <message>
      <location filename="../helpers/grid.py" line="133" />
      <source>Could not enumerate windows.</source>
      <comment>Error warning while enumerating windows</comment>
      <translation>No se pudieron enumerar las ventanas.</translation>
    </message>
  </context>
  <context>
    <name>WindowPickerDialog</name>
    <message>
      <location filename="../dialogs/window.py" line="40" />
      <source>Select Window</source>
      <comment>Select Window dialog title</comment>
      <translation>Selección de ventana</translation>
    </message>
    <message>
      <location filename="../dialogs/window.py" line="53" />
      <source>Filter windows</source>
      <comment>Filter windows placeholder</comment>
      <translation>Filtrar ventanas</translation>
    </message>
    <message>
      <location filename="../dialogs/window.py" line="98" />
      <source>Error</source>
      <comment>Could not list windows error</comment>
      <translation>Error</translation>
    </message>
    <message>
      <location filename="../dialogs/window.py" line="99" />
      <source>Could not list windows.</source>
      <comment>Could not list windows error</comment>
      <translation>No se pudieron listar ventanas.</translation>
    </message>
    <message>
      <location filename="../dialogs/window.py" line="150" />
      <source>No selection</source>
      <comment>No window selected warning title</comment>
      <translation>Ventana no seleccionada</translation>
    </message>
    <message>
      <location filename="../dialogs/window.py" line="151" />
      <source>Select a window first.</source>
      <comment>No window selected warning</comment>
      <translation>Selecciona una ventana primero.</translation>
    </message>
  </context>
  <context>
    <name>WindowTileItem</name>
    <message>
      <location filename="../grid/item.py" line="444" />
      <source>Open in window</source>
      <comment>Menu action</comment>
      <translation>Abrir en ventana</translation>
    </message>
    <message>
      <location filename="../grid/item.py" line="447" />
      <source>Create profile for this window</source>
      <comment>Menu action</comment>
      <translation>Crear perfil para esta ventana</translation>
    </message>
    <message>
      <location filename="../grid/item.py" line="449" />
      <source>Copy window info</source>
      <comment>Menu action</comment>
      <translation>Copiar información de la ventana</translation>
    </message>
    <message>
      <location filename="../grid/item.py" line="581" />
      <source>Profile: {0}</source>
      <comment>Badge tooltip</comment>
      <translation>Perfil: {0}</translation>
    </message>
  </context>
</TS>
