# BABESTU - Prototipo funcional PrEP

Este repositorio contiene una **base funcional inicial** para una app de soporte a pacientes en PrEP y su panel backend clínico.

## Qué incluye

- Lógica de negocio en Python para:
  - validación de prerregistro por código hospitalario.
  - estado de protección ("PROTEGIDO" / "En Riesgo") según adherencia.
  - cálculo de hora habitual y disparo de recordatorio.
  - hitos/gamificación por adherencia y consumo.
  - alertas de stock de comprimidos.
  - resumen de 30 días para backend clínico.
  - priorización de pacientes por analíticas (ámbar/rojo).
- FAQ offline para chatbot sin internet.
- Pruebas unitarias para reglas principales.
- Documento de arquitectura y pantallas (app paciente + backend).

## Ejecutar pruebas

```bash
python -m unittest discover -s tests -p 'test_*.py'
```

## Nota

La UI móvil/web y el backend HTTP no están implementados todavía; este primer entregable establece la **lógica validada** y la especificación para iterar rápidamente hacia una app real.
