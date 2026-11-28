# Guion del video DevOps (3–5 min)

## Preparación (ANTES de grabar)

```powershell
pip install -r requirements.txt
pytest -v                      # debe pasar (3 tests)
git add -A
git commit -m "feat: API Flask + PostgreSQL + CI"
git tag v1.0.0-stable          # versión estable a la que volveremos
git push origin main --tags
```

Deja abiertas: VS Code, pestaña GitHub (repo + Actions), terminal, navegador.

## 0:00–0:30 — Repositorio y arquitectura
- Muestra el árbol: `app/`, `Dockerfile`, `docker-compose.yml`, `.github/workflows/ci-cd.yml`.
- Di: "API Flask, PostgreSQL en contenedor, Docker Compose para orquestar, GitHub Actions para CI".
- Endpoints: `/health`, `/db-check`, `POST /items`.

## 0:30–1:30 — GitHub Actions
- Abre `ci-cd.yml` y explica los pasos: checkout → Python 3.12 → dependencias → pytest → docker build.
- Dispara en push y pull request a `main`.

## 1:30–2:30 — Ejecución fallida y corregida
1. Rompe el código a propósito, en `app/main.py` cambia en `health()`:
   `"status": "ok"` → `"status": "caido"`
2. ```powershell
   git commit -am "fix: cambio de health (ROMPE)"
   git push
   ```
3. En Actions muestra el ❌ rojo: falla `test_health_ok` en el paso pytest.
4. Corrige (`"status": "ok"`), commit y push: ✅ verde.

## 2:30–3:30 — Docker, PostgreSQL y app funcionando
```powershell
docker compose up --build -d
docker compose ps                       # db healthy + web up
curl http://localhost:5000/health
curl http://localhost:5000/db-check     # {"database":"connected"}
curl -X POST http://localhost:5000/items -H "Content-Type: application/json" -d "{\"name\":\"Laptop\"}"
docker exec -it devops_postgres psql -U postgres -d devops_db -c "SELECT * FROM items;"
```

## 3:30–4:30 — Prueba exitosa, caso de error y recuperación
- Éxito: el `POST /items` anterior devuelve 201.
- Error (validación): 
  `curl -X POST http://localhost:5000/items -H "Content-Type: application/json" -d "{\"name\":\"\"}"` → 400.
- Error (BD caída): `docker compose stop db` y luego `curl http://localhost:5000/db-check` → 500 `database: error`.
- Recuperación a versión estable:
  ```powershell
  docker compose start db
  git checkout v1.0.0-stable          # o: git revert <commit_malo>
  docker compose up --build -d
  curl http://localhost:5000/db-check # connected otra vez
  ```
