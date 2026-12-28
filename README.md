# API de Inventario y Tickets de Soporte

API REST sencilla para un área de soporte técnico: registra los equipos de cómputo de una empresa y los tickets de mantenimiento de cada equipo.

La hice como proyecto personal, pensando en lo que hago en mi trabajo de soporte (inventario de equipos y seguimiento de fallas).

## Tecnologías

- Python 3.11 y Flask
- SQLite (la base de datos `inventario.db` se crea sola al arrancar)
- Docker

## Endpoints

| Método | Ruta | Qué hace |
|---|---|---|
| GET | `/` | Revisa que la API esté funcionando |
| GET | `/equipos` | Lista todos los equipos |
| POST | `/equipos` | Registra un equipo nuevo |
| GET | `/tickets` | Lista todos los tickets |
| POST | `/tickets` | Crea un ticket de mantenimiento para un equipo |

### Registrar un equipo

```bash
curl -X POST http://localhost:5000/equipos \
  -H "Content-Type: application/json" \
  -d '{"nombre": "Laptop Dell Latitude", "numero_serie": "SN-102030", "estado": "Funcional"}'
```

- `estado` es opcional; si no se manda, queda como `Funcional`.
- Si el número de serie ya existe, responde `400` con un mensaje de error.

### Crear un ticket

```bash
curl -X POST http://localhost:5000/tickets \
  -H "Content-Type: application/json" \
  -d '{"equipo_id": 1, "descripcion": "No enciende la pantalla"}'
```

- `estado_ticket` es opcional; si no se manda, queda como `Abierto`.
- Si el equipo no existe, responde `404`.
- La fecha de creación se guarda automáticamente.

## Cómo correrla

### Con Docker

```bash
docker build -t api-inventario .
docker run -p 5000:5000 api-inventario
```

### Sin Docker

```bash
pip install -r requirements.txt
python app.py
```

La API queda en `http://localhost:5000`.

## Seguridad

Las consultas a la base de datos usan parámetros (`?`) para evitar inyección SQL.

## Próximas mejoras

- Editar y cerrar tickets (PUT / DELETE).
- Filtrar equipos por estado.
- Pruebas automáticas con pytest.

## Autor

Brayan Misael Vazquez Mata · [github.com/Misael-vz](https://github.com/Misael-vz) · [Portafolio](https://misael-vz.github.io/mi-portafolio-web/)
