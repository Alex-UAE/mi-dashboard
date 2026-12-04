# Reglas de Firebase Realtime Database

Firebase reportó: **«cualquier usuario puede leer y escribir toda la base de datos»**. Esto es real: hoy las reglas son `.read: true` y `.write: true`. No se puede corregir desde el HTML ni desde este equipo sin credenciales de administrador; hay que hacerlo en la consola.

## Opción recomendada (segura)

1. Firebase Console → **Authentication** → **Sign-in method** → activar **Anónimo**.
2. Realtime Database → **Rules** y pegar:

```json
{
  "rules": {
    ".read": "auth != null",
    ".write": "auth != null",
    "opencodePermissions": {
      ".read": "auth != null",
      ".write": "auth != null"
    }
  }
}
```

3. **Publicar**.
4. Avisarme: hay que añadir el SDK de Firebase Auth al dashboard para que cada dispositivo entre de forma anónima. Sin ese paso, la app dejará de sincronizar.

## Opción rápida (reduce el riesgo, no lo elimina)

Si no quieres activar Auth ahora, al menos limita qué se puede escribir:

```json
{
  "rules": {
    ".read": true,
    ".write": false,
    "dashboard": {
      ".write": "newData.hasChildren(['tasks']) && newData.child('tasks').isList()"
    },
    "opencodePermissions": {
      ".write": "newData.hasChild('updatedAt')"
    },
    "syncEvent": {
      ".write": "newData.hasChild('at')"
    }
  }
}
```

> Esto evita borrar la base completa desde cualquier sitio, pero **cualquiera que conozca la URL todavía puede escribir**. La única forma real de asegurarla es con Authentication + reglas `auth != null`.

No pongas correos, contraseñas ni claves en las reglas.
