# Arquitectura propuesta (v1)

## 1) App de paciente (móvil)

### Onboarding y acceso
- Login con `código hospital + contraseña`.
- Primer login obliga cambio de contraseña.
- Opción "mantener sesión iniciada".
- Activación de biometría tras definir primera contraseña.
- Solo acceso con código hospital válido del prerregistro presencial.

### Educación sexual y PrEP
- Contenido editable desde backend.
- Bloques: qué es PrEP, acceso, ITS, sexo seguro, ONG, recursos.
- FAQ asistida por chatbot **offline** con base local (sin internet).
- Lenguaje inclusivo, no técnico, visual y accesible.

### Pantalla principal
- Estado superior:
  - `PROTEGIDO` con escudo y banderín verde, si adherencia válida 30 días + horario ±4h.
  - `En Riesgo` con icono de duda y banderín amarillo claro en caso contrario.
- Calendario sincronizado al sistema con día actual resaltado en círculo rojo estilo manuscrito.
- Registro diario múltiple de eventos (más de un icono por día).

### Recordatorio de medicación
- Si la hora actual supera en +1h la media de tomas de los últimos 3 días, push:
  - "Piensa en ti, toma tu medicación".

### Logros
- Mensajería gamificada por rachas de adherencia (3, 7, 30, 60, 90, 180, 360).
- Alerta de reducción de daños si consumo de sustancias se registra en >3 días.

### Gestión de salud
- Recogida de medicación: fecha + comprimidos entregados.
- Alerta cuando stock calculado <7 comprimidos (1 comprimido/día).
- Visualización de últimas analíticas.
- Mensajería con equipo médico.
- Solicitud de cita (telefónica/presencial).
- Descarga de volantes PDF de analítica.

## 2) Backend clínico

### Roles
- Administrativo.
- Enfermería.
- Médico.

### Módulos
1. **CMS educación sexual y PrEP** (editar contenidos).
2. **Panel codificado de pacientes** (enfermería + médico):
   - adherencia PrEP 30d (%),
   - consumo por sustancia (30d),
   - encuentros sexuales (30d),
   - analíticas con resaltado:
     - ámbar: valor fuera de rango de laboratorio,
     - rojo: autotoma (orina/rectal/faríngeo) distinta de negativo.
3. **Exportación Excel** (solo médico):
   - por paciente,
   - promedios globales.
4. **Solicitudes y mensajes** (administrativo + médico).
5. **Carga de analíticas** (administrativo + enfermería + médico).
6. **Carga de PDFs de volantes** (administrativo + enfermería + médico).

## 3) Datos de prueba
- Código `BB003`:
  - HSH de 34 años.
  - Nunca PrEP ni PEP previas.
  - Consume chemsex ocasionalmente.
