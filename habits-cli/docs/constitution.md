# Constitution — habits-cli

1. **Stack mínimo:** Solo Python stdlib + `click` (CLI) + `sqlite3` (persistencia). Nada más.
2. **Spec viva:** Cada cambio parte de un test que falla. El test es la especificación.
3. **Lógica pura:** El dominio (hábitos, rachas) no conoce la CLI. Input/output separados.
4. **Tests obligatorios:** 80% cobertura mínima. Falla el CI si cae por debajo.
5. **Datos sin magia:** SQLite local, un archivo `.db` que el usuario puede inspeccionar.
6. **Español todo:** Código, mensajes CLI, docstrings — el desarrollador junior lo lee en su idioma.
