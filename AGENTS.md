# WineCommercialStudio

## Ambiente

- Blender 5.1.2 em `C:\Program Files\Blender Foundation\Blender 5.1\blender.exe`.
- MCP for Blender 2.9, protocolo 22, registrado como `blender` no Codex. Addon do Blender em `%APPDATA%\Blender Foundation\Blender\5.1\scripts\addons\blender_mcp.py`.
- Conexão local em localhost:9876, inicialização automática ativa e telemetria desativada.
- Cycles com OptiX na RTX 3060. Python integrado 3.13.9. uv 0.12.17 disponível no sistema.

## Operação

- Consulte o status do addon e os objetos antes de editar uma cena aberta. Preserve projetos existentes.
- Use o MCP para operações ao vivo e inspeção da viewport. A alternativa é executar scripts com o Blender em segundo plano.
- Consulte os comandos PowerShell no README. `scripts/create_bottle.py` remove todos os objetos do arquivo carregado e deve rodar em uma sessão nova. `scripts/validate_scene.py` reabre a cena e grava a prévia e o relatório.
- A cena principal está em `scenes/001_base_wine_bottle.blend`. Mantenha o produto na origem, em metros, com apresentação métrica em milímetros.
- Mantenha os componentes separados e nomeados com o prefixo Bottle_. Preserve o contato do vidro com Z=0, as superfícies fechadas e o UV dos rótulos.
- Aplique arquivos originais dos clientes diretamente como texturas. Preserve textos, fontes e logotipos. Não use reconstrução generativa.
- Valide dimensões, topologia, materiais e render após alterações. Salve novos estudos em arquivos próprios para preservar a base.
- Evite serviços pagos e integrações externas sem solicitação explícita. Não acrescente animações ou simulações à base sem solicitação.

## Versão premium

- Preserve `001_base_wine_bottle.blend`. A versão atual está em `scenes/002_premium_wine_bottle.blend`.
- As artes SVG e máscaras PNG estão em `assets/labels/`. O material frontal possui um controle de modo para aplicar a arte original de clientes.
- Execute `scripts/render_premium_validation.py` em segundo plano para gerar os três renders. Execute `scripts/validate_premium.py` para comparar o vidro com 001 e verificar interseções.
- A validação atual mede 746,58 mL e 15 mm de espaço de ar até a rolha. Consulte `references/premium_validation.json`.

## Estúdio 003

- A cena atual é `scenes/003_professional_studio.blend`. Preserve 001 e 002.
- O controlador `Bordeaux | Product controller` tem pivô na base. A coleção `ASSET | Bordeaux 750` está registrada no Asset Browser.
- As câmeras permanentes são `CAM_Hero_Product` e `CAM_Macro_Label`.
- Use `scripts/render_studio.py` com `--preview` ou `--final` após o separador `--`. O render final usa 2400 × 3000 e OptiX.
- Os scripts de refinamento são sequenciais e destinam-se à reconstrução em uma cópia do projeto. Consulte o README.
