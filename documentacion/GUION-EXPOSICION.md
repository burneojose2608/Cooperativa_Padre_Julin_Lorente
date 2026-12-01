# Guion para la exposición

**Plataforma de referidos y gamificación — Cooperativa Padre Julián Lorente**  
**12 minutos · 6 diapositivas · Diagramas en Enterprise Architect**

Equipo, cada persona prepara las diapositivas que le corresponden, ensaya su parte y deja abierto lo que mostrará. Usaremos el **registro de cuenta** como ejemplo común para conectar los requisitos, los diagramas, el código y las pruebas.

## Reparto y tiempos

| Tiempo | Responsable | Parte |
|---|---|---|
| 0:00–1:15 | **Jefferson Paredes** | Diapositivas 1 y 2. Portada, problema y objetivo. |
| 1:15–3:30 | **José Burneo** | Diapositiva 3. Requisitos, épica, historia y trazabilidad. |
| 3:30–7:45 | **Valeria Chuncho** | Diapositiva 4. Arquitectura y cuatro diagramas en Enterprise Architect. |
| 7:45–10:55 | **Evelyn Riofrio** | Diapositiva 5. Demostración de los sprints 1 y 2. |
| 10:55–11:30 | **Jefferson Paredes** | Diapositiva 6. Resultados y cierre. |
| 11:30–12:00 | **Equipo** | Margen para cambios de ventana o demoras. |

Los nombres se tomaron del Documento de Visión. Jefferson debe confirmar la escritura de su nombre antes de exportar la portada, porque figura de otra forma en el documento de preguntas.

## Jefferson Paredes — Introducción y cierre

### Diapositiva 1 — Portada

**En pantalla:** nombre del proyecto, cooperativa y los cuatro integrantes.

> Buenos días. Presentamos nuestra plataforma de referidos y gamificación para la Cooperativa Padre Julián Lorente. Vamos a explicar qué necesidad atiende, cómo la llevamos al diseño y qué podemos demostrar de los dos primeros sprints.

### Diapositiva 2 — Problema y objetivo

**En pantalla:** seguimiento de referidos, participación de socios y gestión por roles.

> La cooperativa necesita dar seguimiento a las personas invitadas y registrar cuándo una conversión genera puntos. La plataforma permite al socio compartir su invitación, consultar sus movimientos y participar en actividades. El personal autorizado gestiona los procesos que corresponden a su rol. Una cuenta general puede ingresar a la plataforma y acceder a las funciones de socio cuando la cooperativa confirme su condición. José va a explicar cómo esas necesidades se traducen en requisitos e historias.

### Diapositiva 6 — Resultados y cierre

**En pantalla:** 14 módulos trazados, 91 relaciones HU–RF y 224 pruebas de backend aprobadas en PostgreSQL aislado.

> Mostramos cómo el registro se conecta desde el requisito hasta el diseño y cómo funcionan los recorridos de los dos primeros sprints. La última regresión de backend aprobó 224 pruebas en una base aislada. Quedan verificaciones operativas, como carga, disponibilidad y compatibilidad completa entre navegadores. Gracias por su atención.

## José Burneo — Requisitos y trazabilidad

### Diapositiva 3 — Del requisito a la prueba

**En pantalla:**

- **Negocio:** gestionar la incorporación y participación de las personas.
- **Usuario:** crear una cuenta.
- **Funcional:** registrar la cuenta y validar los datos.
- **No funcional:** dar mensajes de error comprensibles, RNF-17.

**Cadena de ejemplo**

`UR-01` → `RF-01-1` → Épica de usuarios y perfiles → `HU-001` → `CU-G02`  
`RegistroView.post` → `ServicioRegistro.registrar_cuenta` → pruebas de registro

> Los requisitos de negocio explican qué busca la cooperativa. Los de usuario recogen lo que la persona necesita hacer. Los funcionales indican qué debe hacer el sistema, y los no funcionales establecen condiciones verificables.
>
> Tomemos el registro. El UR-01 representa la necesidad de crear una cuenta. El RF-01-1 especifica el registro dentro del módulo de usuarios y perfiles. Se desarrolla mediante la HU-001 y se vincula al caso de uso CU-G02. En el código, `RegistroView.post` recibe y valida la solicitud. Cuando los datos pasan la validación, `ServicioRegistro.registrar_cuenta` coordina el alta.
>
> Para el RNF-17 tenemos una prueba que envía un correo inválido, un teléfono inválido y una fecha de nacimiento futura. Comprueba que la API devuelva los tres errores juntos. Valeria va a mostrar cómo se representa ese mismo registro en el modelo.

**Preparación.** Abre la matriz filtrada por `HU-001` para poder mostrar el símbolo, el archivo, la línea y la evidencia si el docente lo pide. [Matriz de código vigente](entregable/trazabilidad/TRAZABILIDAD-CODIGO-VIGENTE.csv)

## Valeria Chuncho — Arquitectura y diagramas

### Diapositiva 4 — Arquitectura de la plataforma

**En pantalla:** React → Django REST Framework → PostgreSQL. Debajo, vista de escenarios, vista lógica y vista de procesos.

> React presenta las pantallas. Django REST Framework recibe las solicitudes y aplica las validaciones y permisos. PostgreSQL conserva los datos y el historial. Voy a abrir Enterprise Architect y seguir el mismo ejemplo de registro para explicar qué muestra cada diagrama.

### Enterprise Architect en vivo

Abre el modelo revisado y deja preparadas las cuatro pestañas. Los diagramas se muestran directamente en Enterprise Architect. [Modelo revisado](Modelo-negocio-Padre-Julian-Lorente-revisado.eapx)

| Qué mostrar | Qué decir |
|---|---|
| **Casos de uso** · 40 s | “En `Vista_Escenarios` identificamos a la persona usuaria y ubicamos el registro dentro de CU-G02. Este diagrama muestra quién inicia la interacción y qué objetivo persigue.” |
| **Clases** · 45 s | “En `Vista_Logica` vemos las responsabilidades del registro. `ServicioRegistro` coordina el alta, `PadronRepository` consulta el padrón y `UsuarioRepository` crea la cuenta.” |
| **Secuencia `SD-G02`** · 1 min 30 s | “En `Vista_Procesos` abrimos la secuencia y la leemos de arriba hacia abajo. `FormRegistro` envía la solicitud a `RegistroView`, que valida la entrada y llama a `ServicioRegistro.registrar_cuenta`. El servicio comprueba duplicados y consulta el padrón. Si el estado es activo, se habilita la cuenta como socio. Si la persona no consta, se crea una cuenta general. Si figura inactiva o falla la consulta, se rechaza el alta. Las notas también muestran la edad mínima y el registro del consentimiento.” |
| **Actividades `DA-01`** · 45 s | “Este diagrama muestra las decisiones del flujo general de registro, referidos y recompensas. La habilitación como socio y la conversión comercial son pasos distintos. Los puntos por referido se acreditan cuando se confirma la conversión. Evelyn va a mostrar qué ve el socio en la plataforma.” |

**Preparación.** Deja listo el zoom de las clases y la secuencia. Si preguntan por trazabilidad en EA, muestra los vínculos de la HU-001 con el RF y el caso de uso, y su etiqueta `TrazabilidadCodigoVigente`.

## Evelyn Riofrio — Demostración de los sprints

### Diapositiva 5 — Qué funciona en los dos primeros sprints

| Sprint 1 | Sprint 2 |
|---|---|
| Registro, inicio de sesión y acceso por rol | Invitación por código de referido y consulta de puntos |

> En el Sprint 1 trabajamos el registro y el acceso. En el Sprint 2 incorporamos el código de referido y la consulta de puntos. Voy a mostrar un recorrido breve con datos de demostración.

### Demostración en el navegador

| Paso | Qué hacer | Qué decir |
|---|---|---|
| **Registro** · 45 s | Abre el formulario con datos sintéticos preparados y una fecha correspondiente a una persona menor de edad. Muestra el mensaje. | “La plataforma exige 18 años cumplidos. Con esta fecha el formulario impide continuar. La API también valida la edad.” |
| **Invitación** · 1 min | Cambia a la sesión de socio preparada, abre **Mis referidos** y muestra el enlace en una ventana privada. | “Este es el código del socio. Quien abre el enlace puede solicitar información o crear una cuenta. Si solicita información, debe confirmar que acepta el contacto mediante el enlace que recibe.” |
| **Puntos** · 45 s | Regresa al panel del socio, abre **Movimientos de puntos** y señala un movimiento que ya esté cargado. | “El socio puede ver el origen del movimiento y su efecto en el saldo. Los puntos por referidos se acreditan cuando se confirma la conversión comercial. Este movimiento ya estaba cargado para la demostración.” |

> Con eso terminamos la demostración. Jefferson va a cerrar con la evidencia de las pruebas.

**Preparación.** Deja el formulario, la sesión de socio y la invitación en pestañas separadas. Confirma que la cuenta de prueba tenga código y al menos un movimiento visible. Lleva capturas de respaldo por si se interrumpe la demo.

## Antes de presentar

- **Jefferson:** reúne las seis diapositivas, comprueba los nombres y exporta una copia en PDF.
- **José:** comprueba la cadena `UR-01 → RF-01-1 → HU-001 → CU-G02` y prepara la evidencia de registro.
- **Valeria:** deja listos los cuatro diagramas en EA y comprueba en Word la paginación y legibilidad del Anexo 5. [Documento de Visión con anexos](Documento%20de%20Vision%20con%20anexos.docx)
- **Evelyn:** ensaya con la cuenta de prueba y prepara capturas de registro, invitación y puntos.
- **Equipo:** ensaya de corrido con cronómetro y confirma quién enviará el Documento de Visión al docente antes de exponer.

Para la defensa individual, cada integrante prepara una respuesta con un aporte real. **“Yo trabajé en ___. Se puede ver en ___. Comprobé que funciona haciendo ___.”** Todos deben poder explicar la diferencia entre **crear una cuenta**, **validar a un socio** y **confirmar una conversión comercial**.
