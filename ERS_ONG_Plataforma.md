# Especificación de Requisitos de Software (ERS)
## Según estándar IEEE 830

---

# 1. Introducción

## 1.1 Propósito
El propósito de esta Especificación de Requisitos de Software (ERS) es describir detalladamente los requerimientos funcionales y no funcionales del sistema web para la gestión de eventos, voluntarios y certificaciones para ONGs. Este documento está destinado a desarrolladores, analistas, gestores de proyecto y demás interesados.

## 1.2 Alcance
El sistema permitirá a ONGs gestionar eventos, reclutar voluntarios, asignar tareas, registrar asistencia, emitir certificados y generar reportes. El software se desarrollará con Python (Flask) para backend y HTML/CSS/JavaScript para frontend.

## 1.3 Definiciones, acrónimos y abreviaturas
- **ONG**: Organización No Gubernamental.
- **ERS**: Especificación de Requisitos de Software.
- **RF**: Requerimiento Funcional.
- **RNF**: Requerimiento No Funcional.

## 1.4 Referencias
- IEEE 830-1998 Standard for Software Requirements Specification.

## 1.5 Visión General del Documento
Este documento presenta el sistema, su funcionalidad, restricciones, interfaces, requerimientos detallados y características de usuarios.

---

# 2. Descripción general

## 2.1 Perspectiva del producto
El sistema funcionará como una plataforma web modular. Los usuarios interactuarán mediante interfaces responsivas, mientras que el backend gestionará operaciones de negocio, base de datos y generación de certificados PDF.

## 2.2 Funciones del producto
El sistema ofrecerá:
- Gestión de usuarios y roles.
- Creación y administración de eventos.
- Inscripciones y asignación de tareas.
- Registro de asistencia.
- Generación de certificados.
- Reportes y ranking de voluntarios.

## 2.3 Características de los usuarios
### Administrador ONG
Gestiona la ONG, eventos, voluntarios y reportes.

### Coordinador
Crea eventos, asigna tareas, registra asistencia y emite certificados.

### Voluntario
Se inscribe a eventos, visualiza tareas, asistencia y certificados.

## 2.4 Restricciones
- Backend en Python Flask.
- Frontend en HTML, CSS, JavaScript.
- Certificados en PDF.
- Seguridad basada en roles.

## 2.5 Suposiciones y dependencias
- Los usuarios disponen de conexión a internet.
- La ONG proporciona datos y plantillas para certificados.

---

# 3. Requerimientos específicos

## 3.1 Interfaces externas
### 3.1.1 Interfaces de usuario
Interfaz web responsiva con menús para:
- Eventos
- Tareas
- Asistencia
- Certificados
- Reportes

### 3.1.2 Interfaces de hardware
Ninguna especial, solo navegador moderno.

### 3.1.3 Interfaces de software
- API REST JSON entre frontend y backend.
- Generación de PDF mediante librerías Python.

### 3.1.4 Interfaces de comunicación
HTTP/HTTPS.

---

## 3.2 Requerimientos funcionales

### RF-01 Autenticación y gestión de usuarios
El sistema permitirá registro, inicio de sesión, recuperación de contraseña y control de roles.

### RF-02 Gestión de ONG
Registro de ONG, configuración de datos y administración de usuarios.

### RF-03 Creación y gestión de eventos
Administradores y coordinadores podrán crear, editar y eliminar eventos y actividades.

### RF-04 Inscripción de voluntarios
Los voluntarios podrán inscribirse, cancelar inscripción y recibir notificaciones básicas.

### RF-05 Asignación de tareas
Coordinadores asignarán tareas a voluntarios asociadas a actividades.

### RF-06 Registro de asistencia
Se registrará asistencia con control de horas trabajadas por voluntario.

### RF-07 Generación de certificados
Se generarán certificados PDF personalizados por evento y voluntario.

### RF-08 Reportes
Incluye reportes por voluntario, por evento y por horas trabajadas.

### RF-09 Ranking de voluntarios
Sistema de puntuación basado en compromiso, asistencia y horas trabajadas.

---

## 3.3 Requerimientos no funcionales

### RNF-01 Rendimiento
Tiempo de respuesta inferior a 3 segundos en carga normal.

### RNF-02 Usabilidad
Interfaz clara, mensajes de error adecuados y navegación intuitiva.

### RNF-03 Seguridad
Hash de contraseñas, validación de entradas y manejo seguro de sesiones.

### RNF-04 Mantenibilidad
Arquitectura modular MVC, código documentado y uso de Git.

### RNF-05 Disponibilidad
Alta disponibilidad con tiempo de inactividad mínimo (según infraestructura).

---

# 4. Atributos del sistema

## 4.1 Confiabilidad
El sistema debe registrar eventos y asistencia sin pérdida de datos.

## 4.2 Seguridad
Control de acceso por rol y validación de datos.

## 4.3 Mantenibilidad
Código organizado y documentado para facilitar futuras extensiones.

## 4.4 Portabilidad
Ejecutable en cualquier servidor compatible con Python/Flask.

---

# 5. Otras consideraciones

## 5.1 Reglas de negocio
- Certificados solo disponibles para voluntarios con asistencia mínima.
- Ranking basado en puntos configurables por ONG.

## 5.2 Futuras ampliaciones
- Integración con calendarios externos.
- APP móvil.
- Notificaciones push.


---
