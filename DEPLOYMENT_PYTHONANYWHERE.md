# 🚀 Guía de Despliegue en PythonAnywhere

Esta guía te ayudará a desplegar tu aplicación Escribing en PythonAnywhere.

---

## 📋 Requisitos Previos

1. Cuenta en [PythonAnywhere](https://www.pythonanywhere.com/)
2. Tu código subido a un repositorio Git (GitHub, GitLab, etc.)

---

## 🔧 Pasos para el Despliegue

### 1. Clonar el Repositorio en PythonAnywhere

Abre una consola Bash en PythonAnywhere y ejecuta:

```bash
cd ~
git clone https://github.com/TU_USUARIO/TU_REPOSITORIO.git
cd TU_REPOSITORIO
```

### 2. Crear un Entorno Virtual

```bash
mkvirtualenv --python=/usr/bin/python3.10 escribing-env
```

O si ya existe:

```bash
workon escribing-env
```

### 3. Instalar Dependencias

```bash
pip install django pillow
# Añade cualquier otra dependencia que uses
```

### 4. Configurar Variables de Entorno (Opcional pero Recomendado)

Edita tu archivo `.bashrc` o crea un archivo `.env`:

```bash
nano ~/.bashrc
```

Añade al final:

```bash
export DEBUG=False
export SECRET_KEY='tu-clave-secreta-super-segura-aqui'
```

Guarda (Ctrl+O, Enter, Ctrl+X) y recarga:

```bash
source ~/.bashrc
```

### 5. Ejecutar Migraciones

```bash
python manage.py migrate
```

### 6. Crear Superusuario

```bash
python manage.py createsuperuser
```

### 7. Recopilar Archivos Estáticos

**⚠️ IMPORTANTE:** Este es el paso clave para los archivos estáticos.

```bash
python manage.py collectstatic --noinput
```

Esto copiará todos los archivos estáticos (CSS, JS, imágenes) desde:
- `static/` (tus archivos)
- Archivos del admin de Django
- Otros archivos de apps instaladas

Hacia la carpeta `staticfiles/`.

### 8. Configurar la Aplicación Web en PythonAnywhere

#### 8.1. Crear una Nueva Web App

1. Ve a la pestaña **Web** en PythonAnywhere
2. Click en **Add a new web app**
3. Selecciona **Manual configuration** (NO uses el wizard de Django)
4. Selecciona **Python 3.10**

#### 8.2. Configurar el Virtual Environment

En la sección **Virtualenv**:
- Path: `/home/TU_USUARIO/.virtualenvs/escribing-env`

#### 8.3. Configurar el archivo WSGI

Click en el link del archivo WSGI y reemplaza todo el contenido con:

```python
import os
import sys

# Añadir el directorio del proyecto al path
path = '/home/TU_USUARIO/TU_REPOSITORIO'
if path not in sys.path:
    sys.path.append(path)

# Configurar Django settings
os.environ['DJANGO_SETTINGS_MODULE'] = 'escribing_project.settings'

# Importar la aplicación WSGI de Django
from django.core.wsgi import get_wsgi_application
application = get_wsgi_application()
```

**Reemplaza:**
- `TU_USUARIO` con tu nombre de usuario de PythonAnywhere
- `TU_REPOSITORIO` con el nombre de tu repositorio

#### 8.4. Configurar Archivos Estáticos

En la sección **Static files**, añade estas dos entradas:

| URL | Directory |
|-----|-----------|
| `/static/` | `/home/TU_USUARIO/TU_REPOSITORIO/staticfiles` |
| `/media/` | `/home/TU_USUARIO/TU_REPOSITORIO/media` |

**Ejemplo:**
- URL: `/static/`
- Directory: `/home/alberdotpy/Escribing/staticfiles`

- URL: `/media/`
- Directory: `/home/alberdotpy/Escribing/media`

### 9. Recargar la Aplicación

Click en el botón verde **Reload** en la parte superior de la página Web.

---

## ✅ Verificación

1. Visita tu sitio: `https://TU_USUARIO.pythonanywhere.com`
2. Verifica que los estilos se carguen correctamente
3. Prueba el login en `/admin/`
4. Verifica que las imágenes subidas funcionen

---

## 🔍 Solución de Problemas

### Los archivos estáticos no se cargan (CSS/JS no funcionan)

**Problema:** La página se ve sin estilos.

**Solución:**

1. Verifica que ejecutaste `collectstatic`:
   ```bash
   python manage.py collectstatic --noinput
   ```

2. Verifica la configuración en `settings.py`:
   ```python
   STATIC_URL = '/static/'
   STATICFILES_DIRS = [BASE_DIR / 'static']
   STATIC_ROOT = BASE_DIR / 'staticfiles'
   ```

3. Verifica la configuración de Static files en PythonAnywhere:
   - URL: `/static/`
   - Directory: Ruta completa a `/staticfiles`

4. Recarga la aplicación web

### Error 500 - Internal Server Error

**Solución:**

1. Revisa los logs de error en PythonAnywhere:
   - Pestaña **Web** → **Log files** → **Error log**

2. Verifica que `DEBUG = False` en producción

3. Asegúrate de que `ALLOWED_HOSTS` incluye tu dominio:
   ```python
   ALLOWED_HOSTS = ['TU_USUARIO.pythonanywhere.com']
   ```

### Las imágenes subidas no se muestran

**Solución:**

1. Verifica la configuración de Media files en PythonAnywhere:
   - URL: `/media/`
   - Directory: Ruta completa a `/media`

2. Asegúrate de que la carpeta `media` existe:
   ```bash
   mkdir -p ~/TU_REPOSITORIO/media
   ```

### Cambios en el código no se reflejan

**Solución:**

Después de hacer cambios en el código:

1. Haz `git pull` en la consola de PythonAnywhere
2. Si cambiaste modelos, ejecuta migraciones:
   ```bash
   python manage.py migrate
   ```
3. Si cambiaste archivos estáticos:
   ```bash
   python manage.py collectstatic --noinput
   ```
4. **Recarga la aplicación** en la pestaña Web

---

## 🔐 Seguridad para Producción

### Antes de desplegar, asegúrate de:

1. **Cambiar DEBUG a False:**
   ```python
   DEBUG = False
   ```

2. **Usar una SECRET_KEY segura:**
   - No uses la que viene por defecto
   - Genera una nueva: https://djecrety.ir/

3. **Configurar ALLOWED_HOSTS correctamente:**
   ```python
   ALLOWED_HOSTS = ['TU_USUARIO.pythonanywhere.com']
   ```

4. **No subir credenciales a Git:**
   - Usa variables de entorno
   - Añade archivos sensibles a `.gitignore`

---

## 📝 Comandos Útiles

```bash
# Activar entorno virtual
workon escribing-env

# Ver logs en tiempo real
tail -f /var/log/TU_USUARIO.pythonanywhere.com.error.log

# Ejecutar shell de Django
python manage.py shell

# Crear migraciones
python manage.py makemigrations

# Aplicar migraciones
python manage.py migrate

# Recopilar archivos estáticos
python manage.py collectstatic --noinput

# Actualizar código desde Git
git pull origin main
```

---

## 🎯 Resumen de Configuración de Archivos Estáticos

**En `settings.py`:**
```python
STATIC_URL = '/static/'
STATICFILES_DIRS = [BASE_DIR / 'static']  # Tus archivos durante desarrollo
STATIC_ROOT = BASE_DIR / 'staticfiles'     # Archivos recopilados para producción
```

**En PythonAnywhere (pestaña Web → Static files):**
- URL: `/static/` → Directory: `/home/TU_USUARIO/TU_REPOSITORIO/staticfiles`
- URL: `/media/` → Directory: `/home/TU_USUARIO/TU_REPOSITORIO/media`

**Comando a ejecutar:**
```bash
python manage.py collectstatic --noinput
```

---

## 📚 Recursos Adicionales

- [Documentación oficial de PythonAnywhere para Django](https://help.pythonanywhere.com/pages/DeployExistingDjangoProject/)
- [Documentación de Django sobre archivos estáticos](https://docs.djangoproject.com/en/5.1/howto/static-files/deployment/)

---

¡Buena suerte con tu despliegue! 🚀

