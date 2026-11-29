# Sistema de Gestión de Inventario

Aplicación de gestión de inventario desarrollada en Python
con persistencia de datos mediante SQLite.

El sistema permite administrar productos y controlar las
entradas y salidas de existencias desde la terminal.

## Funcionalidades

- Registro de productos.
- Consulta de productos y sus existencias.
- Registro de entradas de inventario.
- Registro de salidas de inventario.
- Validación de datos ingresados.
- Prevención de existencias negativas.
- Almacenamiento persistente de datos.
- Edición de productos existentes.
- Eliminación de productos con confirmación.
- Historial de entradas y salidas de inventario.
- Registro automático de fecha y hora de movimientos.
- Registro automático del stock inicial.
- Conservación del historial de productos eliminados.
- Consistencia de datos mediante transacciones SQL.

## Tecnologías utilizadas

- Python
- SQLite
- Git
- GitHub

## Requisitos

- Python 3

No requiere dependencias externas.

## Instalación

Clonar el repositorio:

```bash
git clone https://github.com/Alessandromf7/inventario-python.git
cd inventario-python
```

Ejecutar la aplicación:

```bash
python3 app.py
```

La base de datos se crea automáticamente al iniciar
la aplicación.

## Próximas mejoras

- Interfaz web con Flask.
- Pruebas automatizadas.
- Integración con Docker.

## Estado del proyecto

En desarrollo.
