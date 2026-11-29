# Transmisor Reed-Solomon - Proyecto Final de Álgebra Lineal Avanzada

Este proyecto implementa el algoritmo Reed-Solomon de corrección de errores para corregir errores simulados por un canal de ruido en una transmisión.

Las dos adiciones originales al proyecto fueron: implementar modo de codificación extendida, donde se puede usar todo valor Unicode válido menor a 7^3; e implementar un algoritmo que convierte imágenes a *ASCII Art* para transferir imágenes en forma de caracteres por el medio.

Todo el código fue escrito por mí.

## Requerimientos

El proyecto está hecho en Python.

Instalar dependencias:

```bash
   pip install -r requirements.txt
```

El proyecto depende de tres librerías:
- streamlit (para renderizar la página)
- opencv (para convertir las imágenes)
- numpy (como dependencia de ovencv)

## Uso

Correr el programa:
```bash
   streamlit run
```