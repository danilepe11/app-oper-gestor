# Suite de pruebas base para APP-OPER-GESTOR

Este paquete contiene una propuesta inicial de pruebas unitarias para las piezas visibles del MVP:

- servicios de autenticación
- servicio de validación
- utilidades del importador Excel
- seguridad JWT y hashing
- handlers de excepciones
- endpoints de importación, logs, personas y autorizaciones
- endpoint raíz de la app

## Estructura esperada del proyecto

Las pruebas asumen imports con esta estructura:

- `app.core.security`
- `app.core.exceptions`
- `app.services.auth_service`
- `app.services.validation_service`
- `app.services.excel_importer`
- `app.api.v1.endpoints.*`
- `app.main`

## Ejecución

```bash
pip install -r requirements-test.txt
pytest
```

## Cobertura y SonarQube

Estas pruebas usan `pytest-cov` para generar `coverage.xml`, archivo que SonarQube puede consumir directamente.
