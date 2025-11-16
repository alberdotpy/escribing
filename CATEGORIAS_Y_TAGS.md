# 🏷️ Categorías y Etiquetas en Retos

## ✅ Implementación Completada

Se han agregado **categorías** y **etiquetas (tags)** al sistema de retos de escritura.

---

## 📋 Nuevas Características

### 1. **Categorías**
Las categorías son clasificaciones predefinidas con colores personalizados:

- 🟣 **Fantasía** - Historias de mundos mágicos y criaturas fantásticas
- 🔵 **Ciencia Ficción** - Relatos futuristas y tecnológicos
- 🔴 **Terror** - Historias de miedo y suspenso
- 🩷 **Romance** - Historias de amor y relaciones
- 🟠 **Humor** - Relatos cómicos y divertidos
- 🟣 **Misterio** - Historias de enigmas y detectives
- 🟢 **Aventura** - Relatos de exploración y acción
- 🟣 **Drama** - Historias emotivas y profundas
- 🟤 **Histórico** - Relatos ambientados en el pasado
- 🔵 **Poesía** - Versos y composiciones poéticas

**Características:**
- Cada categoría tiene un color único en formato hexadecimal
- Un reto puede tener **múltiples categorías**
- Se pueden gestionar desde el panel de administración
- Aparecen como badges de colores en las tarjetas de retos

### 2. **Etiquetas (Tags)**
Las etiquetas son palabras clave flexibles que se crean automáticamente:

**Características:**
- Se crean automáticamente al escribirlas (separadas por comas)
- Un reto puede tener **múltiples tags**
- Ejemplos: `fantasía`, `aventura`, `magia`, `dragones`, `medieval`
- Aparecen con el símbolo `#` antes del nombre
- Se pueden usar para búsquedas más específicas

---

## 🎨 Interfaz de Usuario

### **Crear Reto**
Al crear un reto ahora puedes:
1. Seleccionar una o varias **categorías** mediante checkboxes con colores
2. Escribir **etiquetas** separadas por comas (se crean automáticamente)

### **Lista de Retos**
- **Filtros superiores**: Filtra retos por categoría o tag con un solo clic
- **Tarjetas de retos**: Muestran las categorías (con colores) y tags del reto
- **Badges visuales**: Categorías con colores personalizados, tags con estilo neutral

### **Detalle del Reto**
- Muestra todas las categorías y tags del reto en la parte superior
- Diseño visual atractivo con badges de colores

---

## 🔧 Modelos Creados

### **Category**
```python
- name: Nombre de la categoría (único)
- description: Descripción de la categoría
- color: Color en formato hexadecimal (#6366f1)
- created_at: Fecha de creación
```

### **Tag**
```python
- name: Nombre del tag (único)
- created_at: Fecha de creación
```

### **Challenge** (actualizado)
```python
- categories: ManyToMany con Category
- tags: ManyToMany con Tag
```

---

## 📊 Funcionalidades

### **Filtrado**
- Filtra retos por categoría: `?category=1`
- Filtra retos por tag: `?tag=1`
- Los filtros se muestran visualmente en la parte superior de la lista

### **Gestión desde Admin**
- Crear/editar/eliminar categorías con colores personalizados
- Ver y gestionar tags
- Asignar categorías y tags a retos existentes

### **Auto-creación de Tags**
- Al crear un reto, escribe tags separados por comas
- Si el tag no existe, se crea automáticamente
- Los tags se convierten a minúsculas para consistencia

---

## 🚀 Cómo Usar

### **Crear un Reto con Categorías y Tags**
1. Ve a "Crear Reto"
2. Llena los campos básicos (título, descripción, consigna)
3. Selecciona una o más **categorías** (checkboxes con colores)
4. Escribe **etiquetas** separadas por comas: `fantasía, dragones, medieval`
5. Haz clic en "Crear Reto"

### **Filtrar Retos**
1. Ve a la lista de retos
2. En la sección "Filtrar por:"
   - Haz clic en una **categoría** para ver solo retos de esa categoría
   - Haz clic en un **tag** para ver solo retos con ese tag
   - Haz clic en "Todas" para quitar los filtros

### **Gestionar Categorías (Admin)**
1. Ve al panel de administración: `/admin/`
2. Navega a "Retos" → "Categorías"
3. Crea nuevas categorías con nombre, descripción y color
4. El color debe estar en formato hexadecimal (ej: `#ff5733`)

---

## 🎯 Ejemplos de Uso

### **Reto de Fantasía Épica**
- **Categorías**: Fantasía, Aventura
- **Tags**: dragones, magia, medieval, épico

### **Reto de Terror Psicológico**
- **Categorías**: Terror, Misterio
- **Tags**: suspenso, psicológico, oscuro

### **Reto de Romance Contemporáneo**
- **Categorías**: Romance, Drama
- **Tags**: amor, contemporáneo, ciudad

---

## 📝 Notas Técnicas

- Las migraciones se han aplicado correctamente
- Se crearon 10 categorías de ejemplo con colores únicos
- Los tags se normalizan a minúsculas automáticamente
- Las relaciones son ManyToMany (un reto puede tener múltiples categorías/tags)
- Los filtros usan prefetch_related para optimizar consultas

---

## ✨ Próximas Mejoras Sugeridas

- [ ] Búsqueda por texto en retos
- [ ] Combinar filtros (categoría + tag)
- [ ] Estadísticas por categoría
- [ ] Tags más populares
- [ ] Sugerencias de tags al escribir
- [ ] Límite de categorías por reto
- [ ] Iconos personalizados para categorías

---

¡Disfruta creando y filtrando retos con categorías y etiquetas! 🎉

