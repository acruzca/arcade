# ARCADE NOVA · Edición 1.0

Colección de **10 juegos originales**, realizados con Python y Pygame Community Edition. Todos comparten un menú, una identidad visual, controles comunes, un sistema local de récords y un pequeño motor reutilizable. Las ilustraciones y efectos se dibujan mediante código; no hay sprites ni música de terceros.

## Instalación en Windows (PowerShell)

Si ya dispones de un entorno virtual con Pygame CE —por ejemplo, el `.venv` de tu proyecto de aprendizaje—, descomprime el ZIP en una carpeta llamada `arcade_nova` dentro del proyecto y ejecuta desde la raíz de tu proyecto:

    .\.venv\Scripts\Activate.ps1
    python -m pip show pygame-ce
    python .\arcade_nova\main.py

Si prefieres que Arcade Nova sea un proyecto independiente, abre la carpeta descomprimida en VS Code y ejecuta:

    python -m venv .venv
    .\.venv\Scripts\Activate.ps1
    python -m pip install -r requirements.txt
    python main.py

En VS Code, selecciona el intérprete `.venv\Scripts\python.exe` si has creado el entorno virtual independiente. Con el entorno padre, selecciona el intérprete de ese proyecto.

Python 3.12 y Pygame CE 2.5.8 son las versiones usadas para las pruebas automatizadas. La dependencia está fijada para reproducibilidad y el código está escrito con sintaxis compatible con Python 3.14. No instales `pygame` y `pygame-ce` simultáneamente.

### En macOS / Linux

    python3 -m venv .venv
    source .venv/bin/activate
    python -m pip install -r requirements.txt
    python main.py

## Uso

- Selección: clic, flechas + Intro, o teclas 1–9 / 0.
- Inicio: Intro, Espacio o clic en la pantalla de instrucciones.
- Esc: volver al menú; desde el menú sale de la aplicación.
- P: pausar / continuar.
- R: reiniciar la partida sin cerrar la colección.
- M: activar o silenciar los efectos de sonido sintetizados.
- Si quieres evitar el menú, puedes abrir un juego directamente:
  `python main.py --juego cumbre`.
- Para pantalla completa: `python main.py --pantalla-completa`.

## Los diez juegos

| Juego | Módulo / argumento `--juego` | Objetivo | Mecánicas y conceptos |
|---|---|---|---|
| Órbita de rescate | orbita | Rescatar 12 balizas | Vectores, puntería, proyectiles, IA de persecución, colisiones |
| Marea viva | marea | Recoger 18 perlas sin quedarse sin oxígeno | Recogida, enemigos, recursos, invulnerabilidad |
| Ruta vectorial | ruta | Recorrer 2.000 m | Carriles, desplazamiento, aparición de obstáculos, turbo y frenado |
| Cumbre de ceniza | cumbre | Alcanzar el observatorio con 6 cristales | Gravedad, salto, plataformas, cámara, puntos de control |
| Prisma de choque | prisma | Desactivar 50 prismas | Rebote vectorial, subpasos de colisión, vidas |
| Jardín guardián | jardin | Resistir cinco oleadas | Rutas, economía, selección de objetivos, torres mejorables |
| Archivo de ecos | archivo | Encontrar diez parejas | Listas, estados de selección, temporización |
| Pulso sináptico | pulso | Acierto de al menos el 70% de 48 impulsos | Ritmo visual, ventanas temporales, rachas, audio sintetizado |
| Laberinto lumínico | laberinto | Recoger tres señales y escapar | Generación procedural DFS, cuadrícula y navegación |
| Red de energía | red | Alimentar los 36 nodos | Máscaras de bits, rotación, grafo y búsqueda BFS |

## Estructura

    arcade_nova/
    ├── main.py             # Menú, bucle, estados y récords
    ├── motor.py            # Clase Game, utilidades de dibujo, partículas y sonido
    ├── juegos/
    │   ├── __init__.py
    │   ├── orbita.py
    │   ├── marea.py
    │   ├── ruta.py
    │   ├── cumbre.py
    │   ├── prisma.py
    │   ├── jardin.py
    │   ├── archivo.py
    │   ├── pulso.py
    │   ├── laberinto.py
    │   └── red.py
    ├── assets/             # Tipografías con sus textos de licencia
    ├── tests/              # Pruebas automatizadas
    ├── requirements.txt
    ├── jugar.bat           # Lanzador opcional en Windows
    └── README.md

El archivo `datos/records.json` se crea automáticamente al obtener un récord. Se guarda localmente y no se emplean servicios en red. El .gitignore excluye esta carpeta y el entorno virtual. Para un entorno de aprendizaje común, es suficiente conservar el código en un subdirectorio del proyecto.

## Cómo estudiar el código

1. Empieza por `archivo.py` para comprender los estados y eventos.
2. Continúa por `marea.py` para trabajar movimiento y colisiones.
3. Revisa `prisma.py` y `cumbre.py` para estudiar física básica.
4. Utiliza `orbita.py` y `jardin.py` como introducción a IA de videojuegos.
5. Finaliza con `laberinto.py` y `red.py` para estudiar algoritmos.

Cada clase hereda de `Game`. El método `event` trata los eventos discretos; `step` actualiza la lógica con delta temporal en segundos; `scene` dibuja el área de juego. El motor gestiona el HUD, las partículas y el flujo de estados. Las coordenadas lógicas son 1040 × 720 y el escalado se gestiona con Pygame.

## Pruebas automatizadas

Desde la carpeta `arcade_nova`:

    python -m unittest discover -s tests -v

Las pruebas utilizan los controladores virtuales SDL (sin abrir una ventana física) y verifican renderizado, bucles de actualización, victorias, navegación, récords y resolución de puzles. Son pruebas funcionales básicas; no sustituyen una partida manual ni validan todos los dispositivos.

## Recursos y licencias

- Pygame CE: dependencia externa instalada mediante pip.
- Space Grotesk y DM Sans: SIL Open Font License 1.1; se incluyen los textos de licencia completos.
- Los diseños geométricos, reglas, títulos y sonidos sintetizados de esta colección están creados específicamente para el proyecto.
