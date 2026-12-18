# Continuidade atual — cena 020

- Estudo de vinho branco scenes/020_bordeaux_white_wine.blend.
- Vinho tinto aprovado scenes/019_bordeaux_final.blend.
- Vidro quase incolor, líquido amarelo-palha e difusor traseiro.
- Luz de fundo de área WHITE WINE | rear area light, potência 4,5 W.
- O material e a luz de fundo foram ajustados visualmente para
  iniciar os estudos de transparência.
- Render renders/020_bordeaux_white_wine.png.
- Scripts scripts/build_white_wine_020.py e make_chardonnay_label_020.ps1.
- Prévias 480 × 720/16 amostras. Final 2400 × 3600/128 amostras.

O painel traseiro foi ampliado para 75 × 65 cm e habilitado em
reflexão para reduzir o contorno escuro. O preenchimento ambiente é 0,12.
A referência fotográfica do usuário orientou bordas claras e fundo
de vidro visível. Há uma comparação experimental apenas com papel branco
refletivo em scenes/020b_white_wine_paper.blend e
renders/020b_white_wine_paper_preview.png. Essa alternativa ainda
precisa de ajuste de uniformidade e é recriada com --paper-only.

# Continuidade atual — cena 019

- Cena principal scenes/019_bordeaux_final.blend.
- Render de avaliação renders/019_bordeaux_final.png (3000 × 4500,
  192 amostras, Cycles). Lente de 100 mm.
- Produto Bordeaux com vinho tinto, cápsula e rótulo aprovados na revisão 018.
- Preserve as iluminações independentes do vidro, da cápsula e do rótulo.
- Controles de reflexão do rótulo e do bocal calibrados para a câmera e
  as dimensões atuais. Recalibre se mudar o enquadramento ou o produto.
- Prévias de 480 × 720 e 16 amostras com --test.
- Scripts scripts/finalize_bordeaux_019.py e scripts/render_bordeaux_019.py.
- Texturas e mapas necessários empacotados no arquivo Blender.

# Continuidade atual — cena 018

- Cena principal scenes/018_bordeaux_hot_stamping.blend.
- Hot stamping metálico polido, rugosidade 0,09–0,17.
- Relevo de borda gerado a partir da máscara de folha e empacotado.
- Rebatedor curvo com intensidade graduada, exclusivo do rótulo.
- Render renders/018_bordeaux_hot_stamping.png e detalhe 018_label_detail.png.
- Script scripts/hot_stamping_018.py.
- Prévias 480 × 720 e 16 amostras. Finais 2400 × 3600 e 128 amostras.

# Continuidade atual — cena 017

- Cena principal scenes/017_bordeaux_paper.blend.
- Papel com textura procedural de algodão prensado.
- Hot stamping dourado com normal e microtextura independentes do papel.
- Iluminação exclusiva do rótulo herdada da 016.
- Render renders/017_bordeaux_paper.png e detalhe 017_label_detail.png.
- Script scripts/texture_label_017.py.
- Prévias 480 × 720 e 16 amostras. Finais 2400 × 3600 e 128 amostras.

# Continuidade atual — cena 016

- Cena principal scenes/016_bordeaux_label.blend.
- Rebatedor curvado inclinado e preenchimento rasante da coleção
  STUDIO 016 | label, vinculados exclusivamente a Bottle_Label.
- Ajuste de raios de reflexão no rebatedor e nas superfícies do estúdio,
  calibrado para o rótulo e a câmera atuais.
- Preserve as iluminações aprovadas de vidro e cápsula.
- Prova renders/016_bordeaux_label_preview.png e final
  renders/016_bordeaux_label.png.
- Script scripts/build_label_016.py.
- Prévias 480 × 720/16 amostras. Final 2400 × 3600/128 amostras.

# Continuidade atual — cena 015

- Cena principal scenes/015_bordeaux_capsule_bead.blend.
- Compensação tonal localizada nas faixas do bocal voltadas ao softbox,
  orientada pela câmera de produto.
- Textura e geometria da cápsula vindas da 014.
- Render final renders/015_bordeaux_capsule_bead.png.
- Script scripts/refine_bead_015.py.
- Prévias 480 × 720 e 16 amostras. Finais 2400 × 3600 e 128 amostras.

# Continuidade atual — cena 014

- Cena principal scenes/014_bordeaux_capsule_texture.blend.
- Cápsula polilaminada acetinada com microtextura e relevos no bocal.
- Preenchimento frontal 0,17 W e luz elevada lateral 0,65 W.
- Ambas com Light Linking exclusivo da cápsula.
- Render renders/014_bordeaux_capsule_texture.png.
- Script scripts/refine_capsule_014.py.
- Prévias 480 × 720 e 16 amostras. Finais 2400 × 3600 e 128 amostras.

# Continuidade atual — cena 013

- Cena principal scenes/013_bordeaux_capsule_fade.blend.
- Cápsula com rugosidade 0,39–0,50 e preenchimento frontal 0,17 W.
- Preserve a câmera e a iluminação do vidro e do rótulo.
- Render final renders/013_bordeaux_capsule_fade.png.
- Script scripts/refine_capsule_013.py.
- Prévias 480 × 720 e 16 amostras. Finais 2400 × 3600 e 128 amostras.

# Continuidade atual — cena 012

A visibilidade glossy e de transmissao da capsula foi desativada para
evitar uma imagem secundaria avermelhada no vidro.

- Cena principal scenes/012_bordeaux_capsule.blend.
- Coleção STUDIO 012 | capsule com luz elevada e rebatedor frontal
  simulado por uma fonte de área. Ambas vinculadas apenas a Bottle_Capsule.
- Preserve a iluminação e a câmera de produto aprovadas na 011.
- Render final renders/012_bordeaux_capsule.png.
- Script scripts/build_capsule_012.py. Render com scripts/render_bordeaux_011.py.
- Prévias 480 × 720 e 16 amostras. Finais 2400 × 3600 e 128 amostras.

# Continuidade atual — cena 011

- Cena principal scenes/011_bordeaux_reflections.blend.
- Preserve as posições manuais dos rebatedores.
- Rebatedor e papel com reflexão glossy ativa e transmissão desativada.
- Somente a luz lateral de área está ativa para o produto.
- A luz de montagem fica desativada. Avalie contraluz em uma versão
  específica para líquido transparente.
- Render renders/011_bordeaux_reflections.png.
- Prévia 480 × 720 e 16 amostras. Final 2400 × 3600 e 128 amostras.
- Scripts em scripts/fix_reflections_011.py, compare_wall_011.py e
  render_bordeaux_011.py.

# Continuidade atual — cena 010

- Cena principal scenes/010_bordeaux_heel.blend.
- Preserve os ajustes manuais do papel e das câmeras.
- Caixa e face do softbox ocultas no render e na viewport. Lâmpada ativa.
- Papel com visibilidade glossy ativa e transmissão desativada.
- Render final renders/010_bordeaux_heel.png.
- Prévia 480 × 720, 16 amostras. Final 2400 × 3600, 128 amostras.
- Scripts em scripts/fix_reflections_010.py, render_bordeaux_010.py e
  compare_paper_010.py.

# Continuidade atual — cena 009

- Use prévias de 480 × 720 e 16 amostras para inspeção. Para renders finais,
  use 2400 × 3600 e 128 amostras com redução de ruído.

- Cena principal scenes/009_bordeaux_reflections.blend.
- Câmeras de 100 mm. Rótulo orientado para a câmera de produto.
- Parede branca à esquerda e papel vegetal com softbox à direita.
- Relevos da base modelados em 12 grupos de três pontos.
- Render renders/009_bordeaux_reflections.png.
- Scripts scripts/build_bordeaux_009.py e scripts/render_bordeaux_009.py.
- Preserve versões anteriores e use novos caminhos ao reconstruir.

# Continuidade atual — cena 008

- Cena principal scenes/008_bordeaux_rounded_studio.blend.
- A 007 inclui os ajustes manuais de iluminação do usuário.
- Perfil refinado pela foto IMG_4550, com proporções visuais aproximadas.
- Cotas mantidas em 302 mm e 75,4 mm; vinho validado em ~749,92 mL.
- Render renders/008_bordeaux_studio.png.
- Scripts scripts/rebuild_bottle_008.py e scripts/validate_bottle_008.py.
- Preserve as cenas anteriores e use caminhos de saída novos.

# Continuidade atual — perfil 007

- Cena principal scenes/007_bordeaux_302mm_studio.blend.
- A 006 preserva o estúdio anterior. A 005b guarda os testes manuais.
- Cotas de referência 302 mm de altura, 75,4 mm máximo, corpo 74,8 mm,
  acabamento 27 mm e nível nominal 75,5 mm abaixo do topo.
- O volume validado da malha do vinho é aproximadamente 749,92 mL.
- Scripts scripts/rebuild_bottle_007.py e scripts/validate_bottle_007.py.
  Preserve cenas anteriores e use caminhos de saída novos.
- Para luzes, consulte a seção da cena 006 abaixo. A arte dos rótulos
  continua empacotada e o UV foi preservado.

---

# Continuidade atual — cena 006

- Cena principal scenes/006_tracing_paper_studio.blend.
- Preserve 005 e a cópia dos testes manuais 005b.
- O estúdio usa parede branca, papel vegetal e softbox independentes.
- Use CAM_006_Product para produto. Para a montagem, use
  CAM_006_Studio_Overview com a camada Studio overview.
- A luz Overview | fill está excluída da camada de produto.
- O script scripts/build_studio_006.py reconstrói a cena a partir de 005b
  e exige um caminho de saída novo. Consulte o README.
- Mantenha rótulos originais e salve novos testes em outra versão.

Histórico anterior abaixo.

---

# Continuidade atual — revisão 005

- Abra `scenes/005_dark_glass_no_floor.blend` para testes manuais de luz.
- Preserve 004 e versões anteriores. Salve cada novo estudo em outra cena.
- A revisão desativa chão e ciclorama; o mundo branco afeta apenas a câmera.
  A absorção do vidro e as bandeiras pretas são ajustáveis.
- As fontes de malha `Key | broad lateral`, `Rim | narrow strip` e
  `Back | diffused transmission` usam nós Emission para intensidade.
- O script de reprodução está em `scripts/revise_dark_glass_no_floor.py`.
- A máquina usada nesta revisão tem Blender 5.2.1 e NVIDIA T1000 4 GiB.
  Verifique o hardware local ao mudar de computador. Consulte o README.
- Preserve a arte original dos rótulos e valide a prévia após mudanças.

As notas históricas seguem abaixo.

---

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
