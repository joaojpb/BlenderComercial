# Cena 020 — Garrafa Chardonnay e iluminação de fundo

Abra scenes/020_bordeaux_white_wine.blend para o estudo de vinho branco.
A cena 019 continua sendo a referência consolidada do vinho tinto.

## Estudo de transparência

- Vidro flint quase incolor, com absorção volumétrica reduzida e
  interface vidro/líquido derivada da cena Bordeaux.
- Vinho branco translúcido em tom palha, com volume de absorção
  ajustado visualmente. A densidade de absorção é 30.
- Luz de fundo de área atrás da garrafa, com 4,5 W, vinculada
  ao painel difusor traseiro. O painel é visível por transmissão
  através do vidro e do vinho.
- Fundo branco para a câmera, sem chão.
- Rótulo Cavallo Chardonnay, mantendo o hot stamping e o papel
  texturizado. Cápsula e iluminações exclusivas preservadas.

Render em renders/020_bordeaux_white_wine.png. A imagem tem
2400 × 3600 pixels, 128 amostras e lente de 100 mm.
Os testes de cor e potência da luz de fundo foram feitos visualmente,
como ponto de partida para o estudo da transparência.

O script scripts/build_white_wine_020.py recebe após -- os caminhos
do novo arquivo Blender e da pasta de imagens do rótulo.
scripts/make_chardonnay_label_020.ps1 gera a variante de arte e
máscara de tinta a partir dos arquivos originais em assets/labels.
As imagens do Chardonnay estão empacotadas no Blender e salvas em
assets/labels/chardonnay. Use scripts/render_bordeaux_019.py
com --test para uma prévia rápida.

O painel traseiro foi ampliado para 75 × 65 cm e habilitado em
reflexão para reduzir o contorno escuro. O preenchimento ambiente é 0,12.
A referência fotográfica do usuário orientou bordas claras e fundo
de vidro visível. Há uma comparação experimental apenas com papel branco
refletivo em scenes/020b_white_wine_paper.blend e
renders/020b_white_wine_paper_preview.png. Essa alternativa ainda
precisa de ajuste de uniformidade e é recriada com --paper-only.

# Cena 019 — Garrafa Bordeaux final para avaliação

O modelo Cavallo de vinho tinto está consolidado em
scenes/019_bordeaux_final.blend, derivado da cena 018 aprovada.
O render inteiro está em renders/019_bordeaux_final.png, com
3000 × 4500 pixels, 192 amostras, Cycles e lente de 100 mm.

## Estado atual do produto

- Perfil Bordeaux com base detalhada, vinho tinto e cápsula modelados.
- Estúdio sem chão e sem contraluz, com parede de rebatedor à esquerda
  e papel vegetal com softbox à direita.
- Cápsula polilaminada acetinada, com relevo no bocal e iluminação
  exclusiva. A correção de contraste do bocal está orientada para a
  câmera de produto.
- Rótulo de papel texturizado com hot stamping metálico independente,
  rebatedor curvo e inclinado, mais luz rasante exclusiva.
- A separação da reflexão do rótulo usa a posição e as dimensões da
  garrafa atual. Recalibre esse controle caso altere a posição ou as
  dimensões do rótulo.
- Materiais e imagens necessários estão empacotados no arquivo Blender.

## Renderização

O script scripts/render_bordeaux_019.py usa a qualidade de avaliação
gravada na cena. O argumento --test reduz a renderização para
480 × 720 e 16 amostras, mantendo a lente e o enquadramento.
Exemplo para executar a partir da raiz do repositório:

```powershell
& $blender -b ./scenes/019_bordeaux_final.blend --python-exit-code 1 -P ./scripts/render_bordeaux_019.py -- ./renders/019_bordeaux_final.png
```

O script scripts/finalize_bordeaux_019.py reproduz a consolidação
a partir da cena 018. As cenas anteriores permanecem no histórico.

# Cena 018 — Hot stamping metálico

Abra scenes/018_bordeaux_hot_stamping.blend. O material dourado tem
metallic 1, rugosidade de 0,09–0,17 e micro-ondulações próprias da
folha prensada. Um mapa de altura suavizado a partir da máscara
original da folha cria o relevo discreto de suas bordas e fica
empacotado no arquivo Blender.

O rebatedor curvo exclusivo do rótulo ganhou uma gradação de
intensidade que produz reflexos metálicos variados e mantém o
dourado legível. O material de papel vem da cena 017.
Render final em renders/018_bordeaux_hot_stamping.png e detalhe
em renders/018_label_detail.png.
O script scripts/hot_stamping_018.py reconstrói a revisão a partir da 017.

# Cena 017 — Textura do papel e hot stamping independente

Abra scenes/017_bordeaux_paper.blend. O papel marfim recebeu uma
textura procedural inspirada em papel de algodão prensado, combinando
relevo irregular, microfibras, grão direcional e variação suave de cor.
O dourado usa a máscara original de hot stamping e um material metálico
com textura e normal independentes do relevo do papel. A tinta não
metálica acompanha o grão da superfície.

A iluminação exclusiva do rótulo permanece configurada na cena.
Render em renders/017_bordeaux_paper.png e detalhe em
renders/017_label_detail.png. O script scripts/texture_label_017.py
aplica o acabamento à cena 016. Render final 2400 × 3600/128 amostras.

# Cena 016 — Iluminação exclusiva do rótulo

Abra scenes/016_bordeaux_label.blend. A coleção STUDIO 016 | label
contém um rebatedor curvado inclinado e uma luz de preenchimento rasante.
O rebatedor é simulado como uma superfície emissiva neutra com intensidade
0,40. Sua geometria é editável em wireframe na viewport. O preenchimento
inferior tem 0,10 W e permite estudar a textura do papel.

Ambas as fontes usam Light Linking exclusivamente para Bottle_Label.
Os materiais dos rebatedores do estúdio controlam os caminhos de reflexão
que chegam do rótulo, de modo que o brilho dourado seja produzido pelo
novo rebatedor com visibilidade difusa desativada para evitar marcas
nos reflexos do vidro. O controle
usa a posição e as dimensões atuais do rótulo e deve ser recalibrado se
for alterada a sua posição. A lâmpada lateral conserva os demais receptores.

A prova está em renders/016_bordeaux_label_preview.png. O render final
em renders/016_bordeaux_label.png usa 2400 × 3600 e 128 amostras.
Use scripts/render_bordeaux_011.py com --test para prévias rápidas.
scripts/build_label_016.py reconstrói a montagem a partir da cena 015.

# Cena 015 — Sombra do relevo à direita da cápsula

Abra scenes/015_bordeaux_capsule_bead.blend. O material da cápsula
recebeu uma compensação tonal direcional nas duas faixas circulares
do bocal, com transição suave do centro para o lado do softbox.
O ajuste reforça a leitura do relevo sobre o brilho da direita.
A compensação está orientada para a câmera de produto da cena,
portanto pode ser reajustada caso a direção de fotografia mude.

Render em renders/015_bordeaux_capsule_bead.png e detalhe em
renders/015_capsule_detail.png. O script scripts/refine_bead_015.py
reconstrói o ajuste a partir da cena 014.

# Cena 014 — Cápsula polilaminada com relevo do bocal

Abra scenes/014_bordeaux_capsule_texture.blend. A cápsula bordô adota
o acabamento acetinado de um polilaminado alumínio/polietileno/alumínio,
material utilizado em cápsulas aplicadas por rolagem. A microtextura
procedural representa o verniz e pequenas marcas de conformação.
A geometria recebeu dois relevos circulares suaves em torno do bocal.
O material também tem uma variação discreta de rugosidade e tonalidade
nas dobras, para destacar o relevo na iluminação frontal.

A luz elevada da cápsula foi reposicionada à direita, com 0,65 W, para
marcar os brilhos horizontais do acabamento. O preenchimento frontal
continua em 0,17 W. Ambas usam Light Linking exclusivo da cápsula.

Referência de material e processo de rolagem:
https://lantoscapsule.com/polylaminated-capsules/
https://www.ekamglobal.com.au/capsules

Render em renders/014_bordeaux_capsule_texture.png. O script
scripts/refine_capsule_014.py aplica a revisão à cena 013.
Use scripts/render_bordeaux_011.py para renderizar.

# Cena 013 — Transição suave na cápsula

Abra scenes/013_bordeaux_capsule_fade.blend. O reflexo na cápsula
ganhou bordas mais suaves com a rugosidade do metal acetinado entre
0,39 e 0,50. A fonte frontal foi ajustada para 0,17 W para compensar
a alteração do material. A luz elevada continua em 0,24 W.
O Light Linking da cena 012 mantém ambas as fontes exclusivas da cápsula.

Render em renders/013_bordeaux_capsule_fade.png. O script
scripts/refine_capsule_013.py aplica o ajuste à cena 012.
Use scripts/render_bordeaux_011.py para renderizar.

# Cena 012 — Iluminação exclusiva da cápsula

A visibilidade glossy e de transmissao da capsula foi desativada para
evitar uma imagem secundaria avermelhada no vidro.

Abra scenes/012_bordeaux_capsule.blend. A coleção STUDIO 012 | capsule
contém uma luz de área elevada e uma fonte de preenchimento frontal.
O rebatedor de isopor é representado por uma fonte de área de baixa
potência, com uma placa de referência vinculada para posicionamento.
As duas fontes usam Light Linking do Cycles com Bottle_Capsule como
único receptor. O vidro e o rótulo conservam a iluminação da cena 011.

A luz frontal tem 0,15 W e a elevada 0,24 W. Ajuste a potência da fonte
frontal para controlar a intensidade da faixa escura da cápsula.
O resultado sai em um único render com a câmera de produto de 100 mm.

Render final em renders/012_bordeaux_capsule.png. O script
scripts/build_capsule_012.py cria a montagem a partir da 011.
O script scripts/render_bordeaux_011.py continua válido para renderizar
a nova cena com --test em 480 × 720 e o modo final em 2400 × 3600.

# Cena 011 — Reflexos do vinho tinto

Abra scenes/011_bordeaux_reflections.blend. As posições manuais dos
rebatedores foram preservadas. O reflexo secundário à esquerda vinha
da transmissão do rebatedor através do vidro. A visibilidade de
transmissão do rebatedor foi desativada e a reflexão glossy permanece.
O papel mantém a mesma configuração da cena 010.

A luz lateral de área permanece ativa. A luz de montagem do estúdio
fica desativada nesta versão. O fundo branco vem do mundo para a câmera.
Para uma futura garrafa com líquido transparente, crie uma versão própria
e avalie a iluminação de fundo.

O render final está em renders/011_bordeaux_reflections.png. Os recortes
renders/011_wall_transmission_on.png e renders/011_wall_transmission_off.png
mostram a comparação. scripts/compare_wall_011.py gera novos recortes.
scripts/fix_reflections_011.py aplica a correção a uma cena ajustada.
scripts/render_bordeaux_011.py usa --test para prévias de 480 × 720 e
16 amostras. O render final usa 2400 × 3600 e 128 amostras.

# Cena 010 — Reflexo na base

Abra scenes/010_bordeaux_heel.blend. A cena preserva as posições manuais
do papel e das câmeras. A caixa e a face física do softbox ficam ocultas
na viewport e no render. A lâmpada de área continua ativa.

Os testes mostraram que o risco forte da base direita desaparece quando
o papel deixa de ser visível a raios de transmissão. A visibilidade
glossy permanece ativa para manter a faixa refletida. A curvatura do
vidro ainda produz uma transição natural junto à base.

O render final está em renders/010_bordeaux_heel.png. O script
scripts/fix_reflections_010.py aplica a correção a uma cena manualmente
ajustada. scripts/render_bordeaux_010.py recebe o caminho de saída após --.
Use --test para prévias de 480 × 720 e 16 amostras. O padrão final usa
2400 × 3600 e 128 amostras. O script scripts/compare_paper_010.py gera
comparações recortadas com a transmissão do papel ligada e desligada.
Os recortes estão em renders/010_transmission_on.png e
renders/010_transmission_off.png.

# Cena 009 — Reflexos e detalhes da base

As prévias usam 480 × 720 e 16 amostras. Os renders finais usam
2400 × 3600 e 128 amostras com redução de ruído.

Abra scenes/009_bordeaux_reflections.blend. O render está em
renders/009_bordeaux_reflections.png. O rótulo foi orientado para a câmera
de produto e todas as câmeras usam 100 mm, com enquadramento compensado.

Os pequenos relevos da base são uma interpretação visual do acabamento
conhecido como stippling. Foram modelados 36 pontos em 12 grupos de três,
com relevo de 0,14 mm. O padrão pode ser ajustado quando houver uma foto
mais próxima da base. Pontos de identificação do molde também podem formar
códigos distintos. A referência técnica está em
https://www.berlinpackaging.com/insights/packaging-resources/glass-containers-faqs

A parede branca e o papel vegetal permanecem editáveis. O controle dos
caminhos de luz reduz imagens repetidas dessas superfícies. Testes com cada
superfície desligada confirmaram a contribuição predominante de cada lado.
O mundo continua branco para a câmera, com contribuição ambiente zerada.

Para reconstruir a partir da 008, execute scripts/build_bordeaux_009.py
no Blender em segundo plano e passe um caminho de cena novo após --.
scripts/render_bordeaux_009.py recebe o caminho do render após --.
Com --test, gera uma prévia e duas imagens de comparação.

# Cena 008 — Ombro arredondado e cápsula longa

Abra scenes/008_bordeaux_rounded_studio.blend. A cena parte da 007 com
os ajustes manuais de iluminação preservados. O perfil foi refinado a partir
das proporções da foto IMG_4550, com ombro mais arredondado, pescoço levemente
cônico e cápsula mais longa. A foto é uma referência visual, sem cotas próprias.
As dimensões de referência de 302 mm e 75,4 mm foram mantidas.
O volume validado da malha de vinho é aproximadamente 749,92 mL.

O render está em renders/008_bordeaux_studio.png. Os scripts
scripts/rebuild_bottle_008.py e scripts/validate_bottle_008.py permitem
reconstruir a partir da 007 e validar/renderizar. Passe caminhos de saída
após -- e use um arquivo de cena novo. A arte e o UV dos rótulos foram mantidos.

# Cena 007 — Perfil Bordeaux de 302 mm

Abra scenes/007_bordeaux_302mm_studio.blend. O estúdio da 006 permanece
com parede branca, papel vegetal e softbox. A garrafa foi reconstruída
com base no desenho dimensional fornecido.

O vidro mede 302 mm de altura, 75,4 mm no ponto mais largo e 74,8 mm
no corpo. O acabamento tem diâmetro de 27 mm. O nível nominal fica
75,5 mm abaixo do topo, a 226,5 mm da base. O volume de malha validado
é aproximadamente 749,92 mL. A espessura do corpo foi ajustada para
esse volume. As curvas entre as cotas são aproximações do desenho.

O render está em renders/007_bordeaux_profile.png. O script
scripts/rebuild_bottle_007.py reconstrói o perfil a partir da 006.
scripts/validate_bottle_007.py verifica as malhas e renderiza.
Ambos recebem caminhos de saída após --. Use um novo arquivo de cena
para a reconstrução. O script preserva a arte e o UV dos rótulos.

As cenas 006, 005b e anteriores continuam disponíveis. Consulte a seção
seguinte para ajustar as luzes e alternar a vista de montagem.

---

# Cena 006 — Parede branca e papel vegetal

Abra scenes/006_tracing_paper_studio.blend. A câmera CAM_006_Product
enquadra a garrafa. O estúdio contém uma parede branca de rebote, papel
vegetal translúcido e um softbox atrás do papel. As peças são independentes.
O chão permanece ausente e o fundo branco é exclusivo da câmera.

Na coleção STUDIO 006 | wall and tracing paper, mova a parede, o papel e
o softbox à vontade. A potência está em 03 | Softbox light, nas propriedades
da luz. O corpo e a face do softbox são objetos separados. O material
Studio | tracing paper diffusion controla a mistura difusa/translúcida.

Para ver a montagem, selecione a camada Studio overview e a câmera
CAM_006_Studio_Overview como câmera da cena. A luz Overview | fill está
excluída da camada de produto e serve à inspeção da montagem.
Os renders estão em renders/006_studio_product.png e
renders/006_studio_overview.png.

A cena 005 original permanece. Os testes que estavam abertos foram
preservados em scenes/005b_manual_lighting_tests.blend. O script
scripts/build_studio_006.py gera a montagem a partir dessa cópia.
Para reproduzir em outro caminho, abra 005b em segundo plano e passe
um destino .blend novo e uma pasta de renders após --. O script usa
OptiX quando disponível e CPU como alternativa.

    blender -b scenes/005b_manual_lighting_tests.blend --python-exit-code 1 -P scripts/build_studio_006.py -- scenes/006_teste.blend renders/teste_006

Histórico anterior abaixo.

---

# Revisão 005 — Vidro escuro sem chão

Abra `scenes/005_dark_glass_no_floor.blend` para continuar os testes de luz.
A revisão preserva a garrafa e o rótulo CAVALLO da 004. O chão e o ciclorama
estão desativados. O fundo branco é visível aos raios da câmera; os demais
raios recebem um ambiente neutro de baixa intensidade. É uma configuração
de estudo óptico, com absorção do vidro e bandeiras pretas ajustáveis.
O resultado está em `renders/005_dark_glass_no_floor.png`.

Para testar manualmente, ajuste as fontes na coleção do estúdio, em especial
`Key | broad lateral`, `Rim | narrow strip` e `Back | diffused transmission`.
As fontes de malha usam a intensidade do nó Emission no material. As bandeiras
ficam na coleção `Optics study | black flags`. Para inspeção, use a câmera
`CAM_Photo_Front` e Cycles. Salve novos testes em outra versão.

O script `scripts/revise_dark_glass_no_floor.py` reproduz a revisão a partir
da 004. Ele exige OptiX e recusa sobrescrever a cena de destino. Exemplo
PowerShell na raiz do projeto, usando caminhos novos

```powershell
$blender = 'C:\Program Files\Blender Foundation\Blender 5.2\blender.exe'
& $blender -b .\scenes\004_photorealistic_bottle.blend --python-exit-code 1 -P .\scriptsevise_dark_glass_no_floor.py -- .\scenes\005_teste.blend .\renders\005_teste.png
```

Em outro computador, ajuste o caminho do Blender. Para renderizar a cena
005, habilite a GPU disponível em Preferences > System e selecione GPU
Compute em Cycles. Sem OptiX, selecione CPU nas propriedades da cena.
O MCP e os drivers são configurações locais de cada computador.

O histórico anterior permanece abaixo.

---

# WineCommercialStudio

Base procedural de uma garrafa Bordeaux para produção comercial. A cena contém vidro, vinho, rolha, cápsula e dois rótulos brancos com UV. Há uma câmera ortográfica e três luzes de área para inspeção. Nenhum cenário, animação ou simulação foi criado.

## Arquivos

- `scenes/001_base_wine_bottle.blend` — cena principal.
- `scripts/create_bottle.py` — geração procedural. Execute em uma sessão nova, pois remove todos os objetos do arquivo carregado.
- `scripts/validate_scene.py` — validação e render local de prévia.
- `renders/001_preview.png` — prévia renderizada com Cycles.
- `references/validation.json` — medidas e resultados da validação.
- `assets/` — pastas para garrafas, rótulos, texturas, materiais e ambientes.

## Ambiente verificado

O Windows possui Blender 5.1.2 e 4.5.4 LTS. A cena foi criada e testada no 5.1.2. O executável está em `C:\Program Files\Blender Foundation\Blender 5.1\blender.exe`. O Python integrado é 3.13.9. O sistema já possuía Python 3.14.6 e uv 0.12.17.

O addon do [MCP for Blender](https://github.com/ahujasid/mcp-for-blender) foi atualizado para a versão 2.9, protocolo 22, no perfil do Blender 5.1. A cópia anterior foi preservada em `work/blender_mcp.previous.py`, fora desta pasta. O registro `blender` já existia no Codex e foi mantido. O servidor usa uvx e o pacote `mcp-for-blender`. O addon inicia automaticamente em localhost:9876. A telemetria e os serviços externos permanecem desativados.

O Cycles reconheceu a RTX 3060 de 12 GB com OptiX habilitado. O driver informado pelo nvidia-smi foi 621.01. A cena está configurada para GPU. Em máquinas sem GPU compatível, altere o dispositivo do Cycles para CPU.

## Linha de comando

No PowerShell, a partir desta pasta, use os comandos abaixo. A geração substitui o arquivo de cena gerado anteriormente.

```powershell
$blender = 'C:\Program Files\Blender Foundation\Blender 5.1\blender.exe'
& $blender --background --python-exit-code 1 --python .\scripts\create_bottle.py
& $blender --background .\scenes\001_base_wine_bottle.blend --python-exit-code 1 --python .\scripts\validate_scene.py
```

A validação grava a prévia e o relatório. O processo em segundo plano pode emitir um aviso de desligamento do addon JewelCraft sobre funções de desenho da GPU. Na execução verificada, o processo terminou com código 0 e o render foi salvo.

## Conexão ao vivo

Abra o Blender 5.1 com o addon habilitado. O MCP permite consultar a cena e executar Python. Se a conexão não voltar após a inicialização, abra a barra lateral com N na viewport, entre em MCP for Blender e selecione Connect to MCP server. Confira o registro com `codex mcp list`. Alterações futuras na configuração do Codex podem exigir encerramento completo e nova abertura do aplicativo.

## Rótulos

As faces dos rótulos usam `LabelUV` com a imagem inteira em coordenadas 0–1. Para aplicar um original, crie um material independente para cada rótulo, carregue o arquivo fornecido em um nó Image Texture e conecte Color a Base Color do Principled BSDF. Use o UV ativo e preserve a proporção do arquivo ao ajustar as dimensões do rótulo. Não reconstrua textos ou logotipos por geração. Os rótulos atuais são brancos e compartilham um material neutro.

## Validação realizada

A conexão MCP foi testada com consulta, criação, alteração e exclusão de um objeto temporário e material. O script foi executado pelo MCP. A cena foi salva, reaberta após reiniciar o Blender e consultada novamente. A viewport e a prévia renderizada foram inspecionadas. O vidro mede 300 × 75 mm e toca Z=0. O volume nominal calculado do líquido é 750 mL. As malhas fechadas de vidro, vinho, rolha e cápsula têm zero arestas não manifold. Os rótulos são superfícies UV com modificador de espessura.

## Versão 002 — Cavallo

`scenes/002_premium_wine_bottle.blend` preserva a cena 001 e a malha original do vidro. O rótulo frontal usa papel marfim procedural, tinta fosca e um shader metálico de ouro com máscaras independentes. O contrarrótulo permanece em branco. O líquido tem menisco, 15 mm de espaço até a rolha e volume medido de 746,58 mL. O volume nominal da embalagem continua sendo 750 mL. A diferença de 3,42 mL decorre do nível escolhido para manter o espaço de ar.

As artes vetoriais e máscaras estão em `assets/labels/`, com PNGs de 3072 × 3215 px. Os três renders locais estão em `renders/002_01_front.png`, `renders/002_02_label.png` e `renders/002_03_foil_side.png`. O terceiro enquadramento usa uma posição lateral alternativa da softbox, aplicada pelo script de render. Os renders foram inspecionados e a iluminação foi ajustada para recuperar a legibilidade.

### Substituição por arte de cliente

No material `Cavallo | paper, ink and gold foil`, substitua a imagem do nó `Client artwork / viewport preview` pelo original do cliente. Para usar a imagem colorida diretamente, ajuste `Client artwork mode (0 = foil, 1 = original)` para 1. O papel mantém sua normal procedural. Para hot stamping, mantenha o modo 0 e substitua as imagens dos nós de máscaras de tinta, ouro e relevo por máscaras alinhadas ao mesmo UV. Use Non-Color para as máscaras e sRGB para a arte. Empacote as novas imagens no arquivo Blender se desejar transportá-lo.

### Reprodução e validação

O script `scripts/generate_label.py` requer fontTools e resvg-py e usa Garamond instalado no Windows. A arte SVG contém letras convertidas em curvas. A partir de uma cópia da cena 001, execute `build_premium.py`, depois `polish_premium.py` e `enable_reusable_materials.py` em sequência. Cada script salva a versão 002. Os scripts de atualização verificam a versão de entrada. Preserve cópias antes de executar novamente.

```powershell
& $blender --background --factory-startup .\scenes\002_premium_wine_bottle.blend --python-exit-code 1 --python .\scripts\render_premium_validation.py
& $blender --background --factory-startup .\scenes\002_premium_wine_bottle.blend --python-exit-code 1 --python .\scripts\validate_premium.py
```

O relatório `references/premium_validation.json` confirma os vértices do vidro idênticos aos da versão 001, ausência de cruzamentos de superfícies entre vidro e componentes, líquido fechado e UV ativo. O render usa Cycles com OptiX na RTX 3060.

## Versão 003 — Estúdio profissional

A cena `scenes/003_professional_studio.blend` mantém as versões anteriores. A garrafa e seu controlador ficam em `ASSET | Bordeaux 750`. O controlador tem pivô na base e reúne vidro, líquido, rolha, cápsula e rótulos. A coleção e o controlador estão registrados como assets, com prévias personalizadas.

O estúdio possui coleções de câmeras, luzes, painéis e ciclorama. Os difusores usam transmissão e espalhamento com bordas graduais. As luzes do rótulo têm vinculação de receptores. A cápsula foi encurtada na parte inferior para expor a linha do líquido. Os materiais ópticos usam grupos editáveis para IOR, absorção e rugosidade. As imagens do rótulo estão empacotadas.

- `CAM_Hero_Product` usa 95 mm e enquadra a garrafa completa.
- `CAM_Macro_Label` usa 110 mm e f/96 para manter a arte em foco.
- `renders/003_hero_product.png` e `renders/003_macro_label.png` são renders de 2400 × 3000.
- Cycles usa GPU OptiX, 192 amostras máximas, amostragem adaptativa e OpenImageDenoise em qualidade alta.

### Render e reprodução

```powershell
& $blender --background --factory-startup .\scenes\003_professional_studio.blend --python-exit-code 1 --python .\scripts\render_studio.py -- --preview
& $blender --background --factory-startup .\scenes\003_professional_studio.blend --python-exit-code 1 --python .\scripts\render_studio.py -- --final
```

As prévias vão para `work/studio_previews`, fora da pasta do projeto. Use `--view hero` ou `--view macro` para uma câmera. Os scripts de construção e refinamento estão em `scripts/`. Para reconstruir a partir de 002, execute em sequência `build_professional_studio.py`, `refine_studio_backlight.py`, `refine_studio_reflections.py`, `refine_studio_finish.py` e `finalize_studio.py`. Faça isso em uma cópia do projeto para preservar os arquivos existentes.

## Versão 004 — Fundo branco e enquadramento centralizado

A cena `scenes/004_reference_studio.blend` mantém a garrafa e o rótulo CAVALLO. O estúdio usa fundo branco e dois painéis com bordas graduais. A câmera frontal centraliza a garrafa, e a câmera de detalhe centraliza o rótulo com bordas de vidro simétricas.

- `CAM_Reference_Product` produz a vista completa em 1440 × 3200.
- `CAM_Reference_Label` produz o detalhe em 2400 × 3000.
- Os renders estão em `renders/004_reference_product.png` e `renders/004_reference_label.png`.

Para renderizar novamente com OptiX, execute a partir da pasta do projeto

```powershell
& $blender --background --factory-startup .\scenes\004_reference_studio.blend --python-exit-code 1 --python .\scripts\render_reference_studio.py -- --final --optix
```

Sem `--optix`, o script usa CPU com quatro threads. Sem `--final`, gera prévias em `work/reference_previews`.

## Fase 04 — Fotografia de produto

Abra `scenes/004_photorealistic_bottle.blend`. O arquivo contém as câmeras
`CAM_Photo_Front`, `CAM_Photo_ThreeQuarter` e `CAM_Photo_Macro`.
O script de render alterna as camadas de vista para centralizar o rótulo.
Consulte [HANDOFF.txt](HANDOFF.txt) para os detalhes da passagem de projeto.

```powershell
& $blender -b .\scenes\004_photorealistic_bottle.blend --python-exit-code 1 -P .\scripts\render_photorealistic.py -- --final
& $blender -b .\scenes\004_photorealistic_bottle.blend --python-exit-code 1 -P .\scripts\validate_photorealistic.py
```

Para reconstrução em uma cópia do projeto, parta de
`004_reference_studio.blend` e execute os scripts em sequência
`build_photorealistic.py`, `refine_photographic_lighting.py`,
`refine_photographic_assembly.py`, `unify_optical_volumes.py`,
`balance_photographic_materials.py`, `finish_photographic_studio.py`,
`refine_capsule_and_ruby.py`, `finalize_photographic_scene.py` e
`refine_final_photography.py`. Os scripts salvam a versão fotográfica.
# Continuidade da Fase 04

Leia [HANDOFF.txt](HANDOFF.txt) para o estado atual, problemas resolvidos,
referências, comandos e instruções para continuar em outro computador.
A cena principal é `scenes/004_photorealistic_bottle.blend`.

