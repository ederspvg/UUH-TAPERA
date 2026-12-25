# SearXNG local (Docker) — ferramenta de busca do projeto

Busca web ilimitada e local para qualquer ferramenta/agente do UUH-TAPERA,
sem gastar tokens de IA nas consultas. A limpeza dos resultados é feita em
Python (`tools/searxng_client.py`): devolve só título/domínio/snippet curto.

## Subir (uma vez, requer Docker Desktop)
1. Instalar WSL2 + Docker Desktop: `tools\searxng\instalar_docker_wsl.bat`
   (eleva com UAC; pode pedir reinício — depois abrir o Docker Desktop e
   aceitar os termos).
2. Subir o container:
   `docker compose -f tools/searxng/docker-compose.yml up -d`
3. Testar: `python tools/searxng_client.py "arvores da mata atlantica"`

Porta local **8888** (o container do DEMETER usa 8080; não colidem).
URL da instância: env `SEARXNG_URL` (padrão `http://127.0.0.1:8888`).

## Usar
- Biblioteca: `from searxng_client import search_clean, fetch_text, is_healthy`
  (`fetch_text(url, min_len=3)` serve para minerar listas de nomes).
- CLI: `python tools/searxng_client.py "busca" --max 5` ·
  `python tools/searxng_client.py --fetch <url> --chars 4000`
- Expansão de nomes do gerador: `python tools/collect_names.py`
  (usa o SearXNG quando ele responde; senão cai nas fontes diretas
  IBGE/Wikipedia e mantém o `tools/names_data.json`).

O cliente tenta subir o container via Compose na primeira chamada se o
Docker estiver disponível (padrão do DEMETER). Se a instância estiver fora,
as chamadas falham rápido e quem chamou decide o fallback.
