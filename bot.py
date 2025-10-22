import discord
from discord.ext import tasks
import os
from dotenv import load_dotenv
from datetime import datetime, timedelta
import asyncio
import pytz

# Limpiar consola al iniciar
os.system("clear")

# Cargar variables de entorno desde .env
load_dotenv()

# Configuración desde variables de entorno
TOKEN = os.getenv("DISCORD_BOT_TOKEN")
CHANNEL_ID = int(os.getenv("CHANNEL_ID", "0")) if os.getenv("CHANNEL_ID") else 0
REMINDER_ROLE_ID = os.getenv("REMINDER_ROLE_ID", "")

# Timezone de España
TIMEZONE_ESPANA = pytz.timezone('Europe/Madrid')

# Configuración de eventos con horarios específicos
EVENTOS = {
    "Lucky Rot": {
        "emoji": "🎲",
        "horarios": [8, 20],
        "duracion_minutos": 20,
        "ultima_notificacion": None
    },
    "Halloween": {
        "emoji": "🎃",
        "horarios": [0, 3, 6, 9, 12, 15, 18, 21],
        "duracion_minutos": 20,
        "ultima_notificacion": None
    }
}

# Variable para almacenar el mensaje del embed
mensaje_embed = None

# Configurar intents del bot
intents = discord.Intents.default()
intents.message_content = True
client = discord.Client(intents=intents)


def calcular_estado_evento(nombre_evento, config):
    """
    Calcula si un evento está activo y cuándo será el próximo.
    Retorna: (activo: bool, timestamp_proximo: int)
    """
    ahora_utc = datetime.utcnow().replace(tzinfo=pytz.utc)
    ahora_espana = ahora_utc.astimezone(TIMEZONE_ESPANA)
    
    duracion_segundos = config["duracion_minutos"] * 60
    horarios = config["horarios"]
    
    hora_actual = ahora_espana.hour
    minuto_actual = ahora_espana.minute
    
    activo = False
    proximo_datetime = None
    
    for hora in horarios:
        inicio_evento = ahora_espana.replace(hour=hora, minute=0, second=0, microsecond=0)
        fin_evento = inicio_evento + timedelta(seconds=duracion_segundos)
        
        if inicio_evento <= ahora_espana < fin_evento:
            activo = True
        
        if ahora_espana < inicio_evento:
            if proximo_datetime is None or inicio_evento < proximo_datetime:
                proximo_datetime = inicio_evento
    
    if proximo_datetime is None:
        dia_siguiente = ahora_espana + timedelta(days=1)
        proximo_datetime = dia_siguiente.replace(hour=horarios[0], minute=0, second=0, microsecond=0)
    
    timestamp_proximo = int(proximo_datetime.timestamp())
    
    return activo, timestamp_proximo


def crear_embed():
    """
    Crea un embed con el estado actual de todos los eventos.
    """
    embed = discord.Embed(
        title="📅 Eventos",
        color=discord.Color.blue()
    )
    
    for nombre, config in EVENTOS.items():
        activo, timestamp_proximo = calcular_estado_evento(nombre, config)
        
        if activo:
            estado = "🟢 **¡Activo ahora!**"
        else:
            estado = f"Siguiente evento en: <t:{timestamp_proximo}:R>"
        
        embed.add_field(
            name=f"{config['emoji']} {nombre}",
            value=estado,
            inline=False
        )
    
    return embed


async def verificar_recordatorios(canal):
    """
    Verifica si hay que enviar recordatorios (10 minutos antes de cada evento).
    """
    ahora_utc = datetime.utcnow().replace(tzinfo=pytz.utc)
    ahora_espana = ahora_utc.astimezone(TIMEZONE_ESPANA)
    
    for nombre, config in EVENTOS.items():
        activo, timestamp_proximo = calcular_estado_evento(nombre, config)
        proximo_datetime = datetime.fromtimestamp(timestamp_proximo, tz=pytz.utc).astimezone(TIMEZONE_ESPANA)
        
        tiempo_restante = (proximo_datetime - ahora_espana).total_seconds()
        
        if 570 <= tiempo_restante <= 630:
            if config["ultima_notificacion"] is None or \
               (ahora_espana - config["ultima_notificacion"]).total_seconds() > 3600:
                
                mensaje = (
                    f"<@&{REMINDER_ROLE_ID}> ⏰ **Recordatorio**\n\n"
                    f"{config['emoji']} El evento **{nombre}** comenzará en aproximadamente 10 minutos!\n"
                    f"Inicio: <t:{timestamp_proximo}:R>"
                )
                
                await canal.send(mensaje)
                config["ultima_notificacion"] = ahora_espana
                
                print(f"✅ Recordatorio enviado para: {nombre} (faltan ~10 minutos)")


@tasks.loop(seconds=15)
async def actualizar_embed():
    """
    Tarea en bucle que actualiza el embed cada 15 segundos.
    """
    global mensaje_embed
    
    canal = client.get_channel(CHANNEL_ID)
    if canal is None:
        print(f"❌ No se pudo encontrar el canal con ID: {CHANNEL_ID}")
        return
    
    try:
        # Verificar si hay que enviar recordatorios
        await verificar_recordatorios(canal)
        
        # Crear el embed actualizado
        embed = crear_embed()
        
        # Si el mensaje existe, actualizarlo
        if mensaje_embed is not None:
            try:
                await mensaje_embed.edit(embed=embed)
                print(f"🔄 Embed actualizado - {datetime.utcnow().strftime('%H:%M:%S')}")
            except discord.NotFound:
                # El mensaje fue eliminado, crear uno nuevo
                print("⚠️ Mensaje eliminado detectado. Recreando...")
                mensaje_embed = await canal.send(embed=embed)
                print(f"✅ Nuevo embed creado - ID: {mensaje_embed.id}")
            except Exception as e:
                print(f"❌ Error al actualizar embed: {e}")
        else:
            # Crear el mensaje por primera vez
            mensaje_embed = await canal.send(embed=embed)
            print(f"✅ Embed inicial creado - ID: {mensaje_embed.id}")
            
    except Exception as e:
        print(f"❌ Error en actualizar_embed: {e}")


@client.event
async def on_ready():
    """
    Evento que se ejecuta cuando el bot se conecta exitosamente.
    """
    print("="*50)
    print(f"✅ Bot conectado como: {client.user}")
    print(f"📡 ID del bot: {client.user.id}")
    print(f"📺 Canal de eventos: {CHANNEL_ID}")
    print("="*50)
    
    # Iniciar la tarea de actualización
    if not actualizar_embed.is_running():
        actualizar_embed.start()
        print("🔄 Tarea de actualización iniciada (cada 15 segundos)")


@client.event
async def on_error(event, *args, **kwargs):
    """
    Manejo de errores del bot.
    """
    print(f"❌ Error en evento {event}: {args}")


# Iniciar el bot
if __name__ == "__main__":
    if not TOKEN:
        print("❌ ERROR: DISCORD_BOT_TOKEN no está configurado")
        print("📝 Configura el secret DISCORD_BOT_TOKEN en Replit")
    elif not CHANNEL_ID or CHANNEL_ID == 0:
        print("❌ ERROR: CHANNEL_ID no está configurado o es inválido")
        print("📝 Configura el secret CHANNEL_ID con el ID del canal de Discord")
    elif not REMINDER_ROLE_ID:
        print("❌ ERROR: REMINDER_ROLE_ID no está configurado")
        print("📝 Configura el secret REMINDER_ROLE_ID con el ID del rol a mencionar")
    else:
        print("🚀 Iniciando bot de Discord...")
        print("📝 Configuración cargada correctamente")
        print("")
        try:
            client.run(TOKEN)
        except Exception as e:
            print(f"❌ Error al iniciar el bot: {e}")
