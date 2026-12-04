<div align="center">

<img src="assets/logo.svg" width="96" alt="">

# t3code-research-workflow

**Flujo de investigación multimodelo para T3 Code**

[![check](https://github.com/Jerry1654/t3code-research-workflow/actions/workflows/check.yml/badge.svg)](https://github.com/Jerry1654/t3code-research-workflow/actions/workflows/check.yml)
[![license](https://img.shields.io/badge/license-MIT-2ea44f)](LICENSE)
![prompts](https://img.shields.io/badge/prompts-%E4%B8%AD%E6%96%87%20%C2%B7%20English-4C8DF6)
![T3 Code](https://img.shields.io/badge/T3%20Code-v0.1.14%20nightly-D97757)

[English](README.md) · [简体中文](README.zh-CN.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · **Español**

</div>

Archivos de prompts y una receta de instalación para hacer trabajo de investigación en [T3 Code](https://t3.codes) repartido entre tres familias de modelos: un modelo dirige la conversación y delega en los demás el asesoramiento, la implementación, la revisión y el trabajo con navegador o los estudios, solo cuando la tarea merece dividirse.

> [!NOTE]
> Es una configuración personal en uso, publicada tal cual, para poder mejorarla en abierto y para que otros puedan copiarla. No es un proyecto oficial de T3 Code.

## Cómo funciona

El modelo con el que hablas es siempre el **líder**. Responde él mismo a lo pequeño y es responsable de la verificación y de la entrega final. Todo lo demás es una subtarea delegada que informa al líder y nunca delega a su vez.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/architecture.es.dark.svg">
  <img src="assets/architecture.es.light.svg" alt="Cómo funciona" width="100%">
</picture>

| Rol | Modelo y nivel de razonamiento | Qué hace | Qué no hace nunca |
|---|---|---|---|
| **Líder** | el modelo con el que hablas (aquí, Claude) | fija interfaces y criterios de aceptación, ejecuta experimentos, verifica, fusiona opiniones, hace commit y push, entrega | aceptar lo que afirma un delegado sin comprobarlo |
| **Asesor independiente** | `gemini-4-carbon` high | escribe un segundo plan sin ver el borrador del líder; revisa frase a frase los textos de cara al exterior | editar archivos, inventar cifras o citas |
| **Implementación** | `gpt-6.2-astra` xhigh | implementa módulos grandes según una interfaz fijada (sin worktree); copia los archivos modificados a la máquina líder con scp | ejecutar experimentos, hacer commit, hacer push |
| **Revisión** | `gpt-6.2-sol` high / xhigh | revisa en solo lectura, dos rondas como máximo; solo bloquea un resultado por una lista fija de clases de problemas | señalar preferencias de estilo |
| **Navegador y estudios** | `gpt-6.2-sol` high | ejecuta flujos de navegador de varios pasos y estudios con varias fuentes, y cita las fuentes | modificar archivos del proyecto |

Tres ideas sostienen casi todo:

| Delegar solo lo que merece dividirse | Las segundas opiniones son a ciegas | Las correcciones se convierten en comprobaciones |
|---|---|---|
| Las preguntas corrientes y los cambios pequeños se quedan con el líder. | El asesor recibe las palabras originales del usuario, no el borrador del líder, y el líder escribe su propio plan en paralelo antes de fusionar los dos. | Cuando se corrige un error, el mismo commit añade un script o una prueba que bloquea toda esa clase de error; una regla escrita es el último recurso. |

## Qué hay en este repositorio

```
prompts/
  zh/   fuente de verdad, los archivos que se usan realmente
  en/   traducción al inglés; el script de comprobación mantiene idéntica su estructura
    LEAD.md            reglas del líder
    lead-workflow.md   parámetros de delegate_task para cada rol
    CARBON.md          reglas del asesor independiente
    GPT.md             reglas de implementación, revisión, navegador y estudios
    entry/CLAUDE.md    archivo de instrucciones globales de Claude Code  (máquina líder)
    entry/AGENTS.md    archivo de instrucciones globales de Codex        (máquina de trabajo)
    entry/GEMINI.md    archivo de instrucciones globales de Antigravity  (máquina de trabajo)
scripts/t3rules.py     comprueba, genera y compara los prompts
config.example.env     los tres valores propios de cada máquina
assets/                figuras del README, generadas por scripts/make_figures.py
```

Los archivos de entrada son tres enrutadores breves: cada uno indica a su modelo que determine si es el líder o una subtarea delegada, y qué archivo de reglas debe leer. Todo lo demás está en los archivos de reglas, así que cada sesión lee solo el archivo de reglas de su propio rol.

Tres valores propios de cada máquina aparecen en los prompts como marcadores y se rellenan desde `local.env` al generar: el nombre de equipo de la máquina de trabajo (`{{WORKER_HOST}}`), su directorio personal (`{{WORKER_HOME}}`) y la dirección de la máquina líder (`{{LEAD_IP}}`).

## Instalación

Necesitas T3 Code instalado en las dos máquinas (aquí, una líder con Linux y una de trabajo con Windows), Python 3.9 o posterior en la máquina líder, acceso SSH de la máquina de trabajo a la líder y cuentas de los proveedores que uses. Los pasos siguientes reproducen la disposición de dos máquinas; para una sola, consulta [Adaptarlo](#adaptarlo).

1. **Arranca T3 Code como servicio en las dos máquinas** y hazlo accesible desde tu red local:

   ```sh
   t3 up --lan
   ```

2. **Instala los proveedores e inicia sesión en ellos:** Claude Code en la máquina líder, y Codex y Antigravity en la máquina de trabajo. Después activa cada uno en los ajustes de proveedores de T3 Code.

3. **Vincula la máquina de trabajo con la líder.** Activa *Settings → Labs → Linked environments* en la máquina líder. Ejecuta `t3 pair` en la máquina de trabajo para obtener un código de emparejamiento (caduca a los cinco minutos de forma predeterminada) y después, en la líder, ejecuta lo siguiente; `<url-de-trabajo>` es la dirección de la LAN en la que responde el T3 Code de la máquina de trabajo:

   ```sh
   t3 environment link <url-de-trabajo> --pairing-code <código> --access full-access
   t3 environment list        # la máquina de trabajo debería aparecer como accesible
   ```

4. **Permite que la máquina de trabajo copie archivos a la líder.** Añade la clave pública SSH de la máquina de trabajo a `~/.ssh/authorized_keys` en la máquina líder y haz un `scp` de prueba desde la máquina de trabajo a la dirección que vas a poner en `LEAD_IP`, para dejar resueltos la confirmación de la clave del host y el acceso sin contraseña.

5. **Genera los prompts** en la máquina líder, desde un clon de este repositorio:

   ```sh
   cp config.example.env local.env      # después edita local.env
   python3 scripts/t3rules.py render --lang en     # o --lang zh
   ```

   Esto escribe `build/lead/` y `build/worker/`, cada uno organizado respecto al directorio personal de esa máquina.

6. **Instálalos.** Copia el contenido de `build/lead/.t3` en `~/.t3` en la máquina líder, y el contenido de `build/worker/.t3` en `.t3` dentro del directorio personal de la máquina de trabajo. Después instala los tres archivos de entrada: `build/lead/.claude/CLAUDE.md` va a `~/.claude/CLAUDE.md` en la líder, y `build/worker/.codex/AGENTS.md` y `build/worker/.gemini/GEMINI.md` van a las mismas rutas dentro del directorio personal de la máquina de trabajo. Son archivos de instrucciones globales: si alguno ya existe, añade al final el texto generado en lugar de sustituirlo.

7. **Pruébalo.** Abre un hilo de Claude en la máquina líder y pídele que verifique la conexión con la máquina de trabajo y traiga la respuesta literal. Después pide un plan con disyuntivas reales, por ejemplo un diseño experimental, y comprueba que aparece un hilo del asesor en la máquina de trabajo.

## Iterar

El repositorio es la fuente de verdad; los archivos instalados son el resultado de la generación.

```sh
# 1. edita prompts/zh/... y haz la misma edición en prompts/en/...
python3 scripts/t3rules.py check         # privacidad, marcadores, paridad zh/en, paridad de los README
python3 scripts/t3rules.py diff-lead     # qué cambiaría en este directorio personal
python3 scripts/t3rules.py render --lang en   # o --lang zh; después copia build/ a su sitio como en el paso 6
```

`check` falla cuando un archivo publicable contiene una dirección IP privada, la ruta de un directorio personal, un nombre de equipo predeterminado de Windows, una dirección de correo o una cadena con forma de token; cuando un prompt existe en un solo idioma; cuando los dos idiomas difieren en títulos, número de viñetas, filas de tabla, marcadores o identificadores de código; o cuando las traducciones del README no se enlazan entre sí o no tienen el mismo número de secciones. El mismo comando se ejecuta en CI en cada push. También falla cuando una figura de `assets/` difiere de lo que genera `scripts/make_figures.py`.

## Adaptarlo

- **Una sola máquina.** Si todos los proveedores están en la misma máquina, quita de `LEAD.md`, `lead-workflow.md` y `GPT.md` las instrucciones sobre `environmentId` y las menciones a "cross-machine delivery", y da al rol de implementación `isolation: "worktree"` para que sus cambios queden en una copia de trabajo aparte hasta que el líder los haya verificado y fusionado.
- **Otros modelos.** Los identificadores de modelo y los niveles de razonamiento están escritos en `LEAD.md` y en la tabla de roles de `lead-workflow.md`. Pide a un hilo de T3 Code que llame a la herramienta `orchestrator_capabilities` y sustitúyelos por lo que indique para tus máquinas. Mantén al asesor en una familia de modelos distinta de la del líder.
- **Otras áreas de investigación.** Las secciones "Data and experiments" y "Review" de `LEAD.md`, y la lista de elementos bloqueantes de `GPT.md`, dan por hecho artículos de aprendizaje automático: semillas, ablaciones, benchmarks públicos, pesos congelados. Cámbialas por los invariantes de tu propio trabajo y conserva el resto.
- **Tono e idioma.** La primera sección de `LEAD.md` fija el idioma y el tono de la conversación. Es una preferencia personal; cámbiala con libertad.

## Notas de diseño

- **Las reglas dicen qué hacer, no por qué.** La historia, las fechas y los motivos quedan fuera de los archivos de reglas, y eso mantiene cada uno lo bastante corto para leerlo entero cada vez que su rol empieza una sesión.
- **El líder verifica; los delegados informan.** Recibir un identificador de tarea no es un éxito, y una respuesta completa no es una verificación. Los experimentos, los commits y los push corresponden solo al líder.
- **Si no está disponible, está bloqueado.** Si falta un modelo o una herramienta, el líder lo comunica en lugar de cambiar a otro modelo sin avisar.
- **La revisión tiene límite.** Dos rondas como máximo, y solo una lista fija de clases de problemas puede bloquear un resultado; todo lo demás es una sugerencia.
- **Una lista de cosas que se preguntan antes, no cautela general.** El líder pregunta antes de borrar datos, gastar dinero, enviar algo al exterior o cambiar la configuración global, y sigue adelante con todo lo demás sin preguntar.

## Origen y agradecimientos

La idea de este flujo de trabajo nació de una publicación de **卡兹克 (Kazike)** en Xiaohongshu; gracias por la inspiración. Para ahorrarme el trabajo, no construí un agente desde cero; antes también probé a conectar un único agente a las tres familias de modelos, pero siempre aparecían problemas de compatibilidad.

Pasar a [T3 Code](https://t3.codes) resolvió gran parte de eso. Hoy su integración con Antigravity funciona muy bien y, combinado con Cockpit Tools, también se integra sin problemas en T3 Code. Además, T3 Code es muy potente por sí mismo: admite agentes repartidos entre varias máquinas, conexión directa desde el móvil y una interfaz de estilo Codex que me gusta mucho, con toda la información de los componentes personalizable.

Mantengo al líder en una máquina aparte sobre todo porque es mi equipo de experimentos, donde Claude corre dentro de un entorno estrictamente aislado. Mi equipo local no tiene requisitos tan estrictos, así que las tareas ligeras pueden ejecutarse directamente allí. Cada uno puede adaptar y personalizar esta colaboración multiagente según sus propias necesidades.

Más adelante planeo explorar el framework de harness `autoresearch`.

## Licencia

[MIT](LICENSE). Los nombres de modelos y herramientas y el comportamiento de T3 Code se describen tal como se observaron en las compilaciones nightly de T3 Code v0.1.14 en diciembre de 2026, y cambiarán.
