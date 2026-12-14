# TutorIA-Lab · CPFIA 4.4

Agente educativo en LangGraph para responder FAQ de un laboratorio, escalar dudas sensibles
y pedir aprobación humana antes de registrar un envío simulado. No envía correos reales.
Los datos de prueba son sintéticos. Adaptación del Laboratorio 12 de INFOTEC por Jorge Enrique González Sevilla.

## Arranque local
1. Crea un entorno virtual de Python 3 y actívalo.
2. Instala con `python -m pip install -r requirements.txt`.
3. Copia `.env.example` a `.env` y agrega tu llave en privado. Solo se usan modelos OpenRouter `:free`.
4. Ejecuta `python src/main.py` desde la raíz. Prueba: «¿Con cuánta anticipación reservo el difractómetro?».
5. Para trazas, configura `LANGSMITH_TRACING=true` y tu llave privada de LangSmith. No compartas `.env`.

## Pruebas funcionales locales (sin API)
`python -m unittest discover -s tests -v`

El PDF y la carpeta de evidencias distinguen la corrida real en Colab de las verificaciones locales.
El ZIP no sustituye el enlace de GitHub si el aula lo exige. Los datos de prueba y los registros son sintéticos.
