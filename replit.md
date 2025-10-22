# Bot de Discord - Seguimiento de Eventos

## Descripción General
Bot de Discord en Python que monitorea y notifica sobre eventos temporales en tiempo real. El bot mantiene un mensaje embed actualizado automáticamente con el estado de los eventos y envía recordatorios antes de que comiencen.

## Características Principales

### 📊 Eventos Monitoreados
1. **🎲 Lucky Rot**
   - Horarios: 08:00 y 20:00 (hora de España)
   - Duración: 20 minutos
   - Recordatorio: 10 minutos antes

2. **🎃 Halloween**
   - Horarios: 00:00, 03:00, 06:00, 09:00, 12:00, 15:00, 18:00, 21:00 (hora de España)
   - Duración: 20 minutos
   - Recordatorio: 10 minutos antes

### 🔄 Funcionalidades Técnicas
- **Actualización automática**: El embed se actualiza cada 15 segundos sin crear mensajes duplicados
- **Estado en tiempo real**: Muestra si un evento está activo con indicador verde (🟢)
- **Timestamps relativos**: Usa formato de Discord `<t:timestamp:R>` para mostrar tiempo restante
- **Recordatorios inteligentes**: Menciona un rol específico 10 minutos antes de cada evento
- **Auto-recuperación**: Si el mensaje es eliminado, se recrea automáticamente
- **Logs detallados**: Muestra en consola cada actualización y recordatorio enviado
- **Timezone España**: Todos los horarios están en hora de España (Europe/Madrid)

## Estructura del Proyecto
```
.
├── bot.py                 # Código principal del bot
├── requirements.txt       # Dependencias de Python
├── .env.example          # Plantilla de variables de entorno
├── .gitignore           # Archivos ignorados por git
└── replit.md            # Esta documentación
```

## Configuración Requerida

### Variables de Entorno (Secrets)
El bot requiere las siguientes credenciales configuradas como Secrets en Replit:

1. **DISCORD_BOT_TOKEN**: Token del bot de Discord
   - Obtenerlo en: https://discord.com/developers/applications
   - Crear una aplicación > Bot > Reset Token

2. **CHANNEL_ID**: ID del canal donde se publicará el embed
   - Activar modo desarrollador en Discord
   - Click derecho en el canal > Copiar ID

3. **REMINDER_ROLE_ID**: ID del rol a mencionar en los recordatorios
   - Click derecho en el rol > Copiar ID

### Permisos del Bot
El bot necesita los siguientes permisos en Discord:
- ✅ Send Messages (Enviar mensajes)
- ✅ Embed Links (Insertar enlaces)
- ✅ Read Message History (Leer historial de mensajes)
- ✅ Mention Everyone (Mencionar roles)

## Arquitectura del Código

### Componentes Principales

1. **Sistema de Cálculo de Eventos** (`calcular_estado_evento`)
   - Determina si un evento está activo en este momento
   - Calcula el timestamp del próximo evento
   - Usa ciclos basados en intervalos de tiempo

2. **Generador de Embeds** (`crear_embed`)
   - Crea el embed visual con información de todos los eventos
   - Muestra estado actual y próximos eventos
   - Actualiza timestamp de última actualización

3. **Sistema de Recordatorios** (`verificar_recordatorios`)
   - Verifica cada 15 segundos si hay eventos próximos
   - Envía recordatorio cuando faltan ~10 minutos
   - Previene recordatorios duplicados con cooldown

4. **Bucle Principal** (`actualizar_embed`)
   - Tarea asíncrona que se ejecuta cada 15 segundos
   - Actualiza el embed existente o crea uno nuevo si fue eliminado
   - Coordina verificación de recordatorios

## Dependencias
- **discord.py 2.3.2**: Biblioteca para interactuar con Discord API
- **python-dotenv 1.0.0**: Carga variables de entorno desde archivo .env
- **pytz 2024.1**: Manejo de zonas horarias (timezone de España)

## Estado Actual
- ✅ Bot implementado con todas las funcionalidades requeridas
- ✅ Sistema de eventos configurado (Lucky Rot y Halloween)
- ✅ Actualización automática cada 15 segundos
- ✅ Recordatorios 10 minutos antes de eventos
- ✅ Auto-recuperación de mensajes eliminados
- ✅ Logs en consola para monitoreo
- 🔄 Pendiente: Configurar credenciales de Discord

## Cambios Recientes
**2025-10-22**: Actualización con horarios específicos de España
- Cambiado a timezone de España (Europe/Madrid)
- Lucky Rot ahora es a las 08:00 y 20:00
- Halloween ahora es cada 3 horas: 00:00, 03:00, 06:00, 09:00, 12:00, 15:00, 18:00, 21:00
- Eliminada información de duración del mensaje embed
- Mejorada precisión de cálculo de eventos con horarios fijos

**2025-10-22**: Implementación inicial completa del bot
- Creada estructura del proyecto
- Implementado sistema de cálculo de eventos
- Configurado sistema de embeds actualizables
- Añadido sistema de recordatorios automáticos
- Implementada auto-recuperación ante mensajes eliminados

## Uso

### Iniciar el Bot
El bot se ejecuta automáticamente en Replit. Una vez configuradas las credenciales:
1. El bot se conectará a Discord
2. Buscará el canal especificado
3. Creará el embed inicial
4. Comenzará el ciclo de actualización cada 15 segundos

### Logs Esperados
```
✅ Bot conectado como: NombreDelBot
📡 ID del bot: 123456789...
📺 Canal de eventos: 123456789...
🔄 Tarea de actualización iniciada (cada 15 segundos)
✅ Embed inicial creado - ID: 987654321...
🔄 Embed actualizado - 14:30:45
✅ Recordatorio enviado para: Lucky Rot (faltan ~10 minutos)
```

## Próximas Mejoras Potenciales
- [ ] Comandos para configurar horarios de eventos dinámicamente
- [ ] Persistencia de datos para recordar el ID del mensaje después de reinicios
- [ ] Más eventos personalizables con diferentes intervalos
- [ ] Panel de configuración con comandos de administrador
- [ ] Notificaciones cuando los eventos finalizan
