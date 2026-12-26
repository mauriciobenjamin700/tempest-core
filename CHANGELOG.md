# Changelog

All notable changes to **tempest-core** are documented here. Format follows
[Keep a Changelog](https://keepachangelog.com/); this project adheres to semantic
versioning.

## [Unreleased]

## [0.24.0] - 2026-12-26

### Added

- **`contrast_ratio` e `relative_luminance` são públicos** (#36), exportados da raiz.
  `contrast_ratio` já existia em `tempest_core.tokens`, mas fora do `__all__`, e a
  luminância era privada — o `tempest-fastapi-sdk` mantinha a própria cópia da
  fórmula. As duas implementações deram a mesma luminância em 144 704 cores (grade
  RGB de passo 5 mais todo `#rgb`) e a mesma razão em 200 000 pares sorteados, com
  diferença zero. `tests/test_contrast.py` fixa valores da cópia do SDK.
- **`Breadcrumb(unstyled=True)`** (#34) deixa a aparência da trilha para a folha de
  estilo da página: migalhas, separadores e raiz saem sem `style` próprio (um
  `style=` explícito continua valendo na raiz). As cores vinham do
  tema claro como `style` inline, que vence qualquer regra sem `!important`; numa
  página com modo escuro por `prefers-color-scheme`, a migalha atual ficava em 1,06:1
  de contraste (medido num browser com o HTML do tempestweb). A semântica não muda
  (`nav`, `aria-current`, `aria-hidden`), e é por ela, mais uma `class` em `attrs`, que
  a folha seleciona cada parte. O padrão é `False`, e a árvore padrão saiu idêntica
  nas 64 combinações comparadas com a 0.23.0.

### Fixed

- **`Color.from_hex` recusa o que não é hexadecimal.** Cada canal passava por
  `int(texto, 16)`, que também aceita sinal, espaço, underscore e dígito Unicode:
  `"#+1+1+1"`, `"# 1 1 1"`, `"#1_11_1"` e `"#１２３"` viravam cor. Agora levantam
  o mesmo `ValueError: invalid hex color` de `"#ggg"`, no construtor e na validação
  do Pydantic. As formas documentadas (`#RGB`, `#RRGGBB`, `#RRGGBBAA`, com ou sem `#`)
  continuam iguais.

## [0.23.0] - 2026-10-17

### Changed

- **Os modelos são construídos sob demanda** (`defer_build=True` na base
  `_CoreModel`). Importar o core construía o validador e o serializador de todos
  os ~260 modelos de uma vez, e a maioria dos apps usa uma fração deles. Medido no
  painel do tempest-webtunnel (tempestweb 0.139.0): no import, 226 modelos do core
  eram construídos e agora são 16 (os que uma constante de módulo instancia).

  Mediana de tempo de CPU no CPython 3.11 (25 rodadas intercaladas): `import
  tempest_core` de 384 ms para 241 ms (−37%); import do app + primeira `view` +
  `model_dump` de 468 ms para 362 ms (−23%). No Pyodide 314 sob Node (8 rodadas):
  `import tempest_core` de 882 ms para 661 ms (−25%); o lado Python inteiro do boot
  de 1018 ms para 830 ms (−18%). A primeira `view` fica mais cara (≈2 → ≈20 ms),
  porque é ali que as classes usadas passam a ser construídas.

  Sem mudança observável: validação, `model_dump`/`model_dump_json`, JSON schema
  (o `widget_catalog()` inteiro sai byte a byte igual), uniões discriminadas,
  árvores recursivas, `frozen`, `extra="forbid"` e `allow_inf_nan=False`. Um
  teste fixa a configuração e força a construção de todo modelo, para uma
  anotação que não resolve falhar na suíte e não no primeiro uso dentro de um app.

## [0.22.0] - 2026-09-27

### Added

- **`AreaChart`, `PieChart` e `RadarChart`** (#24). Faltavam as três formas que
  aparecem em quase todo painel — série acumulada no tempo, composição de um
  total, comparação multi-eixo — e uma app que precisava de pizza desenhava
  `Container`s com `Style` na mão, escolhendo cor por conta.

  Os três abaixam para um `Canvas`, como `LineChart`/`BarChart`, só com o
  vocabulário de desenho existente. `AreaChart` preenche cada série até o zero ou,
  com `stacked=True`, empilha as séries ponto a ponto (ponto que uma série curta
  não tem conta como `0`). `PieChart` recebe `slices: list[tuple[str, float]]`,
  desenha no sentido horário a partir das 12h, tem `hole` para donut e legenda com
  porcentagem. `RadarChart` recebe `axes` + `series`, com `max_value` opcional.

  O contrato de valor é definido, não adivinhado: fatia **negativa** é
  `ValidationError` na construção; fatia **zero** mantém legenda e slot de cor;
  **total zero** desenha o contorno vazio do anel. No radar, valor abaixo de `0`
  fica no centro e acima da escala fica na borda; com menos de 3 eixos só os raios
  são desenhados.

  Arco é polilinha de `LineTo`, **não** `ArcTo`: o renderizador Qt lê o ângulo do
  `ArcTo` no sentido anti-horário e o Compose no horário (`path.arcTo` de cada
  um), então a mesma lista desenharia pizzas espelhadas. Coordenada trigonométrica
  sai arredondada a 3 casas, para a golden não depender do `libm` da plataforma.

- **`tempest_core.dataviz`** — a paleta e a escala que os cinco gráficos
  compartilham, reexportadas da raiz: `chart_palette`, `nice_ticks`, `nice_step`,
  `format_tick`, `linear_map` e as constantes `CHART_MIN_CONTRAST`,
  `CHART_HUE_STEP`, `CHART_MIN_SATURATION`, `NICE_THRESHOLDS`, `NICE_FACTORS`.

  `chart_palette(n)` deriva `n` cores do tema: a cor 0 é o próprio papel do
  `color_scheme`, cada seguinte gira o matiz pelo ângulo de ouro (~137,5°) — o que
  torna a sequência **estável em prefixo**: a série `i` tem a mesma cor com 3 ou 8
  séries — e toda cor anda de tom até **3:1 contra a `surface`**. O limiar é o
  WCAG 2.1 **1.4.11** (contraste não-textual, o critério de linha, barra e fatia);
  o 4.5:1 é de texto, e o texto do gráfico já sai nos papéis `on_surface`. Medido
  nos testes: 7 seeds × 7 famílias × claro/escuro × 12 cores, todas ≥ 3:1, e todo
  par entre as 8 primeiras a ΔE\*76 ≥ 10.

  Medido também: o papel `success` do tema baseline fica em ~2,9:1 sobre a
  `surface` clara — os tokens garantem `on_success` sobre `success`, não `success`
  sobre `surface`. A paleta escurece essa âncora em vez de emiti-la; uma série com
  `color_scheme="success"` explícito continua pintando o papel exato.

  `nice_ticks` usa o passo `1 / 2 / 5 × 10ⁿ` com os limiares do `tickSpec` do
  d3-array 3.2.4 (`√50`, `√10`, `√2` — o algoritmo sob os eixos do recharts, que
  o tempest-react-sdk usa) e alarga o domínio até múltiplos do passo, como o
  `scale.nice()`. Domínio de um valor só, domínio zero e limites invertidos têm
  resposta definida; `nan`/`inf` levantam `ValueError`.

  A fonte citada na issue não traz nenhuma das duas peças: a paleta do
  tempest-react-sdk é lista fixa de hex (`--tempest-chart-1…8`) e o `scales.ts` só
  mapeia valor em rampa sequencial/divergente de tokens. O core deriva do tema
  porque renderiza em Qt, Compose e DOM, onde não existe folha de estilo.

- **`media` nos gráficos**: o `platform_dark_mode` dele resolve um tema `SYSTEM`,
  como no resto do kit.

### Changed

- **`LineChart` e `BarChart` usam a paleta e o eixo novos.** O visual default
  muda:
  - série sem `color_scheme` do `LineChart` deixa de rodar
    `primary → secondary → tertiary → error → …`: a série 0 segue o
    `color_scheme` do gráfico (antes era sempre `primary`) e as seguintes vêm da
    `chart_palette`. Série com `color_scheme` explícito não muda;
  - o eixo Y passa de 4 intervalos iguais do intervalo acolchoado em 5%, com
    rótulo `.1f` (`23.1`), para `nice_ticks` com as casas que o passo pede (`25`);
  - `BarChart` desenha os `labels` que já aceitava e ignorava, e barra negativa
    passa a descer da linha do zero com altura positiva (antes saía com altura
    negativa).

  **Os goldens `h6_barchart_commands` / `h6_linechart_commands` do tempestroid
  mudam** e precisam ser regenerados ao subir o core.

- Os gráficos moram em `tempest_core.components.charts`;
  `tempest_core.components.research` continua exportando `ChartSeries`,
  `LineChart` e `BarChart`.

## [0.21.0] - 2026-09-27

### Added

- **`relative_time`: "há 3 minutos", "ontem", "em 2 dias" pelo idioma do app**
  (#25). Toda tela de lista precisa desse texto, e o core não tinha: saía como
  `str(dt)` ou como versão à mão que erra no plural ("há 1 minutos") e no limite
  ("há 0 segundos", "há 60 minutos").

  Recebe **delta em segundos** (`alvo - agora`), não `datetime`: o core não lê
  relógio, "agora" é decisão do app, e a função fica testável sem congelar
  tempo. O idioma sai do mesmo `Locale` que o app já passa para `translate`, e as
  frases passam pelo próprio `translate` — `translations=` acrescenta idioma ou
  troca frase, e chave que faltar cai no inglês, uma a uma, sem vazar a chave
  crua.

  As regras estão escritas e fixadas em teste: menos de 30 s é "agora" (zero
  incluído); a unidade é a primeira cujo limite o delta não alcança; o
  arredondamento é meio para cima, como o `Math.round` (89 s → "1 minuto", 90 s →
  "2 minutos"); e quando o arredondamento chega ao limite a unidade sobe — 59,5 s
  é "1 minuto", nunca "60 segundos". Esse último passo é a única divergência
  deliberada da fonte (`tempest-react-sdk`, `relativeTime`), que imprime "60 min
  atrás" nesse ponto. Janela, escada de unidades (mês = 30 dias, ano = 365) e
  tabelas são constantes públicas (`RELATIVE_TIME_*`) com teste que as fixa.

  `nan` e infinito levantam `ValueError`, pelo mesmo motivo do guard de finitos da
  0.18.0: dado ruim chegando de fora não pode virar "há inf anos" na tela.

  Tutorial novo: **5. Idioma e tempo relativo** (PT + EN).

## [0.20.0] - 2026-09-27

### Added

- **`Breadcrumb` com destino por passo: `BreadcrumbItem(label, href)`** (#30).
  `items` aceitava só `list[str]` e navegava por `on_select(index)`, que no SSR
  não tem quem resolva: não há callback do lado do servidor. O breadcrumb de um
  navegador de pastas (`bucket / fotos / 2026`, cada passo levando de volta à
  pasta) não saía do widget, e o tempest-bucket mantinha um `FolderBreadcrumb`
  próprio só para isso.

  `items` agora é `list[str | BreadcrumbItem]`. Um item com `href` vira `Text`
  com `tag="a"` e `attrs={"href": ...}` — `<a href>` no renderizador HTML —, com
  a tipografia do LINK (cor, sublinhado) e **sem** o padding, o fundo e o
  `min_height` de 48px da variante, que são a área de toque de um botão: medido
  no Chrome, com a variante inteira cada `<a>` virava uma caixa fora da linha
  de base dos separadores. `str` + `on_select` continua igual para as
  plataformas com evento, e as duas formas convivem na mesma lista.

- **`BREADCRUMB_HREF_SCHEMES`**: o `href` é validado na construção. Label de
  migalha costuma ser dado que o app não escreveu, e o renderizador escapa o
  *valor* do atributo mas não torna um `javascript:` seguro. Referência relativa
  e `http`/`https` passam; `javascript:`, `data:`, `vbscript:`, `file:` e
  caractere de controle levantam `ValidationError`, inclusive nas formas que o
  browser normaliza (`" javascript:"`, `"java\tscript:"`).

### Changed

- **`Breadcrumb` é um landmark de navegação na web.** A raiz sai com
  `tag="nav"` e `aria-label` (novo campo `label`, default `"Breadcrumb"`), a
  última migalha com `aria-current="page"` e os separadores com
  `aria-hidden="true"` — o leitor de tela anuncia os passos, não as barras.
  `tag`/`attrs` passados ao componente se mesclam por cima na raiz. A forma da
  árvore não muda (mesmas chaves, mesma ordem); renderizadores nativos ignoram
  `tag`/`attrs`.

## [0.19.0] - 2026-09-13

### Fixed

- **`DataTable` e `Table` não alinhavam as colunas entre as linhas**
  (tempestweb #214). Não havia grade: cada linha era uma linha flex independente
  cujas células (`grow=1.0`, sem largura) partiam do **próprio** texto. As
  colunas só coincidiam enquanto todas as células tivessem largura parecida —
  ou seja, a tabela ficava ilegível exatamente quando ganhava dado de verdade.
  Medido em Chrome a 1440px, uma linha com um valor de 47 caracteres deslocou
  todas as colunas seguintes **daquela linha** em até 175px.

  Alinhar não exige grade, exige que a coluna `c` parta da mesma base em toda
  linha. As duas tabelas agora derivam uma **trilha compartilhada** do texto
  mais largo de cada coluna — cabeçalho incluído — e cada célula cresce a partir
  dela. A base é estimativa (`nº de caracteres × largura média + padding`),
  porque o core é agnóstico de renderizador e não mede texto; o alinhamento não
  depende da precisão dela, só de ela ser a mesma em todas as linhas, e a sobra
  continua sendo resolvida por `grow`/`shrink` em quem sabe medir.

  Os fundos inline das linhas **continuam inline**, de propósito: os
  renderizadores nativos do tempestroid não têm folha de estilo para pintá-los.

- **`AppBar` estourava em viewport estreita** (tempestweb #215). As `actions`
  iam numa `Row` sem `flex_wrap`, a `Row` externa também não tinha, e o título
  levava `grow=1.0` — então o título ficava com toda a sobra e as ações saíam
  pela direita. Medido a 320px: a borda direita das ações em x=341, o botão de
  logout inalcançável, e `document.scrollWidth` maior que o `clientWidth`, o que
  dá rolagem horizontal na página inteira.

  O componente já **recebia** `media` e o usava só para elevação. Agora ele
  também decide o layout com ele: abaixo do breakpoint `md` do tema a barra vira
  coluna e o título larga o `grow`. As ações passam a quebrar sempre, o que
  segura uma fileira larga mesmo sem `media`. Sem `media` — ou com `width` ainda
  em `0.0`, que quer dizer "não reportado" — nada muda.

## [0.18.0] - 2026-08-29

### Fixed

- **Um `nan` num campo numérico não estragava a propriedade: derrubava o lote de
  patches inteiro** (tempestweb #160). `nan`, `inf` e `-inf` não têm token em
  JSON, e todo renderizador que este core alimenta é alcançado por JSON — o
  encoder do Python escreve as palavras cruas `NaN`/`Infinity` e nenhum
  `JSON.parse` de browser aceita. O batch morria **dentro da decodificação do
  cliente**, antes do transporte, antes do renderizador, antes de qualquer
  diagnóstico. Em 3 de 7 reproduções não houve **nenhuma** linha de console.

  Ninguém digita `nan`: ele chega de dado de fora — `float(metrics["carga_pct"])`
  sobre a string `"NaN"`, uma divisão por zero, um sensor sem leitura — e entrava
  na árvore sem sinal.

  A varredura mostrou que a lacuna era muito maior do que a issue supunha: **68
  modelos** com campo float, **nenhum** guardado. `Slider.value`,
  `ProgressBar.value`, `Shadow.blur`, `DetectionBox`, os comandos de `Canvas` e os
  `Event` de gesto perdiam um lote exatamente como `Style.width`.

  E **limite não substitui finitude**: a issue supunha que campo com bound estava
  seguro, citando `Style.opacity` — mas isso vale só porque ele é limitado dos
  **dois** lados (`inf <= 1.0` é falso). `text_scale` e `aspect_ratio` carregam
  `gt=0.0` e aceitavam `inf` sem reclamar, já que `inf > 0.0` é verdadeiro.

  Todo modelo do pacote passa a herdar `_CoreModel`, que fixa
  `allow_inf_nan=False`; as **49 classes** que herdavam `BaseModel` direto agora
  herdam dele (`Widget` puxa 134 modelos, `Event` 33, `_IRModel` 8). A config do
  Pydantic faz merge, então `frozen`, `extra="forbid"` e `arbitrary_types_allowed`
  de cada subclasse continuam valendo. **222 de 222 modelos guardados.**

  A recusa acontece na **construção**, e o `ValidationError` nomeia o campo
  (`width — Input should be a finite number`) na linha que montou o widget, em vez
  de um serializador falhar depois sem saber qual de mil nós carregava o valor.

- **A baseline avançava antes da entrega, e isso transformava qualquer falha de
  entrega em árvore permanentemente dessincronizada** (tempestweb #160).
  `App._rebuild` e `App.swap_view` faziam `self._current = new` **antes** de
  `self._apply(patches)`. Quando aplicar levantava, o runtime passava a diffar
  contra uma cena que o renderizador nunca recebeu: todo patch seguinte endereçava
  nó inexistente do outro lado, e o erro visível aparecia um rebuild depois, num
  widget sem relação com a causa (`patch path out of range`).

  Os dois pontos passam pelo novo `App._commit`, que entrega primeiro e adota a
  cena nova depois. A ordem é o contrato, e ter um lugar só é o motivo de ser
  método: corrigir só o rebuild agendado deixaria o defeito vivo atrás do
  `swap_view`.

  Falha de entrega agora é **auto-reparável**: a baseline continua descrevendo o
  que o renderizador tem, então o rebuild seguinte regenera o trabalho perdido —
  inclusive um `insert`, que é justamente o que um diff posterior não recuperaria
  se a baseline tivesse andado (a forma exata do relato: um app bar cuja segunda
  ação nunca chegou).

### Migration

Passar `nan`/`inf` para qualquer campo numérico agora levanta `ValidationError`
em vez de ser aceito. Isso é a correção, não um efeito colateral — o valor antes
aceito destruía o lote que o carregava —, mas é comportamento visível novo, no
mesmo espírito da 0.14.0, que passou a recusar kwarg não-declarado.

Valide onde o número entra na árvore:

```python
import math

from tempest_core import Style

carga = float(metricas["carga_pct"])
Style(width=carga if math.isfinite(carga) else 0.0)
```

Achar os pontos de risco: qualquer `float(...)` sobre dado de fora, e qualquer
divisão cujo denominador possa ser zero, que alimente prop de widget.

### Tests

`tests/test_undelivered_batch.py` (13 casos). A varredura de finitude percorre o
pacote com `pkgutil`, então modelo novo é coberto sem ninguém registrar nada.
Medido com cada correção revertida: **7 falham** sem a guarda de finitude, **3**
sem a ordem de `_commit`.

## [0.17.1] - 2026-08-25

### Fixed

- **O carry da 0.17.0 testava veracidade, e prop falsy é valor.** `focusable=False`
  diz *este nó não recebe foco* e `focus_order=0` põe o nó primeiro na travessia —
  os dois são escolha de quem chamou, e os dois chegavam à raiz **como se nada
  tivesse sido passado**. É o mesmo defeito que a 0.17.0 consertou, uma camada
  para dentro.

  A presença agora é explícita: `None` é ausência, mais o `{}` do `attrs`, cujo
  default é dicionário vazio e não `None` — carregar `{}` numa raiz que já tinha
  atributo apagaria o que estava lá.

  Guard: `tests/test_base_props.py` ganha o caso falsy parametrizado e o do
  `attrs` vazio. Medido com a correção revertida: **2 falham**.

## [0.17.0] - 2026-08-25

### Fixed

- **`semantics` era prop declarada que o componente descartava** — e com ela
  `focusable`, `focus_order`, `tag` e `attrs`. Todo `Widget` declara as cinco (vêm
  da base), então `Card(semantics=Semantics(label="Total"))` construía, passava no
  `mypy` e **não chegava a nó nenhum**: um componente não é nó, o `build` o
  substitui pela árvore do `render`, e o que a app pôs nele morria ali. Medido
  sobre os 54 componentes públicos, antes:

  | Prop | Descartada por |
  | --- | --- |
  | `semantics` | **50 de 54** (`ListTile`, `Alert`, `Stat` e `ProgressStepper` repassavam à mão) |
  | `focusable` | **54 de 54** |
  | `focus_order` | **54 de 54** |
  | `tag` | **54 de 54** |
  | `attrs` | **54 de 54** |
  | `key` | 0 de 54 — já resolvido pelo `base_key` na 0.15.0 |

  A consequência foi medida no consumidor: uma grade de vinte itens com uma linha
  de cabeçalho precisa de célula **sem legenda visível**, e célula sem legenda cujo
  `semantics` é descartado é controle sem nome acessível nenhum. O axe reportava
  `label` (**crítico**) em todo campo de um formulário de login, em todo app que o
  usava; quem usa leitor de tela ouvia "caixa de edição" vinte vezes.

  O `build` passa a carregar as cinco props para a raiz que o componente
  renderizou (`CARRIED_PROPS`, agora exportada da raiz do pacote). Um só
  mecanismo, no `build` e não em 54 `render`s, então componente novo ganha o
  comportamento sem o autor saber que a regra existe — e os quatro repasses
  escritos à mão saíram.

  **O `render` é dono do que ele tocou.** Prop que a subárvore renderizada já
  define **em qualquer nó** fica intacta: componente que roteia uma delas para um
  nó próprio tomou uma decisão que a base não tem como adivinhar. Foi medido no
  consumidor: um campo põe o nome acessível no `Input` em que o leitor de tela
  para, e copiar esse nome também para o wrapper sem role anuncia o mesmo
  controle duas vezes e vira `aria-prohibited-attr` (**serious**) numa tela que
  estava limpa. A primeira versão desta correção sobrescrevia, e derrubou **9
  testes da tempestweb 0.113.0**; com a regra de subárvore sobra **1**, e é a
  regeneração do espelho JS (`values.gen.js`) por causa da constante nova.

  A máscara que diz "a subárvore já define isto" é um inteiro unido durante a
  travessia que o reconciliador já fazia — saber isso não custa travessia extra.

  **`style` continua de fora, de propósito.** Componente é documentado como quem
  lê `self.style` e o dobra na árvore que devolve — vários o mesclam num nó
  interno, não na raiz —, então carregar também aplicaria duas vezes.

  Guard: `tests/test_base_props.py` varre os 54, mais o caso aninhado
  (componente que renderiza componente), o merge de `attrs` e a checagem de que
  `CARRIED_PROPS` + `{key, style, attrs}` é a superfície inteira da base — prop
  nova na base que ninguém carregar falha aqui em vez de sumir em silêncio.
  Medido com a correção revertida: **112 dos 167 testes falham**.

## [0.16.0] - 2026-08-25

### Fixed

- **O `Stepper` era escuro por construção: não aceitava tema**
  ([tempestweb#158](https://github.com/mauriciobenjamin700/tempestweb/issues/158)).
  Os dois botões carregavam as constantes fixas `MUTED` (`#374151`) e `ON_SURFACE`
  (`#f9fafb`) de `components/base.py`, e o `Text` do valor também. Num app claro o
  stepper pintava um botão cinza-escuro qualquer que fosse o tema, e **nenhuma prop
  movia isso** — não havia `theme`, `variant`, `color_scheme` nem `size` para
  passar.

  Ele passa a resolver como o resto do kit H2: `variant` (default `SOLID`),
  `color_scheme` (default `"neutral"`), `size` (default `Size.MD`), `theme`
  (`default_factory=current_theme`) e `media`, com os botões vindo de
  `resolve_variant` e o valor lendo o papel `ON_SURFACE` do tema. O `gap` do `Row`
  sai de `10.0` cravado para `theme.space("sm")`.

  Este era o último dos seis componentes do tempestweb#158 — os outros cinco
  (`TextField`, `EmailField`, `PasswordField`, `LoginForm`, `SignupForm`) moram no
  tempestweb e foram corrigidos lá na 0.101.0. O `Stepper` é do core, e por isso
  ficou.

  **Mudança visual para quem já usa:** o cinza escuro antigo era acidente de
  paleta, não escolha; quem dependia dele passa `style=Style(background=...,
  color=...)`, que continua ganhando do resolvido. `docs/gallery/navigation.md`
  (PT + EN) registra o antes/depois.

## [0.15.0] - 2026-08-23

### Fixed

- **BREAKING: a chave de um filho é namespaced pela chave do componente.**
  Componente nomeava nó interno com chave fixa — `key=f"seg-{index}"` no
  `SegmentedControl`, `radio-{index}` no `RadioGroup`, `nav-{index}` na `NavBar`,
  `dt-next` na `DataTable`, `card-body` no `Card`, `field-label` em todo campo BR.
  Evento roteia **por chave**, então duas instâncias na mesma tela disputavam o
  mesmo nome e o handler que respondia era o da instância errada.

  Medido: dois `SegmentedControl` numa tela (tema e qualidade) emitiam
  `seg-0..2` cada um; a busca é depth-first e para no primeiro match, então
  **toda** interação com o segundo controle ia para o primeiro — clicar "Claro"
  no controle de tema mudava a qualidade, e o controle de tema ficava inerte. Os
  runtimes ainda discordavam sobre qual instância errada respondia: o registro de
  handlers do cliente JS resolvia para a última, o Python para a primeira.

  `Component` agora expõe a identidade:

  - `default_key` (`ClassVar[str]`) — o nome do componente, usado quando quem
    chama não passa `key`; cada componente público declara o seu;
  - `base_key` — `self.key or self.default_key`, a chave da raiz emitida;
  - `child_key(sufixo)` — `f"{base_key}-{sufixo}"`, a chave de cada nó interno.

  Todo componente do pacote passou a usar as duas, e o sufixo perdeu a repetição
  do nome do componente (`seg-1` → `<key>-item-1`, `dt-next` → `<key>-next`,
  `card-body` → `<key>-body`, `step-value` → `<key>-value`). Componente sem `key`
  cai em `<default_key>-<sufixo>`, o que preserva a chave antiga onde o sufixo já
  repetia o nome (`appbar-title`, `header-subtitle`, `card-body`).

  É breaking para quem procura nó por chave literal — teste, fixture de
  renderizador, roteamento de evento gravado. Tabela de migração completa em
  `docs/tutorial/keys.md` (PT) / `keys.en.md` (EN). O escopo é maior que o da
  issue de propósito: o defeito era da classe toda (nav/tabs/breadcrumb/
  DataTable/Calendar/pickers/campos BR tinham a mesma colisão), e consertar em
  duas ondas custaria dois releases breaking.

  `tests/test_child_keys.py` fixa o conserto: duas instâncias de cada componente
  interativo, chave única na árvore, handler disparado pela chave como o runtime
  faria — mais um guard parametrizado que reprova componente novo que não declare
  o próprio `default_key`.

  Closes #20.

### Changed

- `Tag` e `StatCard` — presets de `Chip` e `MetricCard` — deixaram de herdar a
  chave default do pai: uma instância sem `key` agora enraíza em `tag` e
  `stat-card`, não em `chip` e `metric-card`. Um `Chip` e uma `Tag` sem `key` na
  mesma tela colidiam.

### Docs

- Nova página de tutorial bilíngue **"4. Chaves e identidade"** (`tutorial/keys.md`
  + `keys.en.md`): como o evento roteia por chave, o contrato
  `default_key`/`base_key`/`child_key`, como escrever componente próprio e a
  tabela de migração de 0.14.x.

## [0.14.0] - 2026-08-22

### Changed

- **BREAKING: um widget recusa campo que não declara.** `model_config` da base
  `Widget` passou a `extra="forbid"`. O default descarta em silêncio o que não
  reconhece, e numa árvore de UI esse silêncio é caro — medido:
  `Container(on_click=handler)` era construído sem reclamar e o handler
  simplesmente deixava de existir (`Container` não declara `on_click`), então o
  clique parecia bug do renderizador e a investigação começava na delegação de
  eventos do cliente em vez de no `model_fields`. Um typo é a mesma falha com
  disfarce pior: `Text(contnet="hi")` renderizava rótulo vazio.

  Agora é `ValidationError` no ponto de construção, com o nome do campo. É
  breaking exatamente para quem já passava kwarg extra sem perceber — a
  população afetada é a que estava sendo prejudicada em silêncio —, e a correção
  é local: use o widget que declara o handler (`Button`, `GestureDetector`), ou
  corrija o nome.

  Não custa desempenho: um widget é construído a cada rebuild, e proibir é de
  graça (o pydantic-core checa o conjunto de chaves que já parseou), enquanto um
  guard por warning custaria uma comparação em Python por widget por frame.

  Fecha mauriciobenjamin700/tempestweb#90.

## [0.13.0] - 2026-08-22

### Added

- **The package root re-exports every public name its submodules declare** —
  343 symbols, up from 101. `from tempest_core import Input` (and `Image`,
  `Checkbox`, `Icon`, `Stack`, `Slider`, `Switch`, `Form`, `Dialog`, `Canvas`,
  `ProgressBar`, `Spinner`, and 231 more) now works.

  The gap was not cosmetic: with two thirds of the surface missing from the root,
  a consumer had no choice but to import from `tempest_core.widgets.inputs` and
  friends. Measured in tempestweb: **50 files** reaching into submodules, against
  that project's own rule of importing from the package root. A partial root is a
  root that teaches people to bypass it.

  Each name is re-exported in **both** forms — `from x import Y as Y` *and* an
  entry in `__all__`. That redundancy is what keeps strict type checkers quiet:
  without the `as` form, basedpyright and Pylance report "private import usage"
  at every consumer call site, and `__all__` alone does not silence it.

- **`tests/test_public_surface.py`** — the guard that keeps the root and the
  submodules from drifting again. It fails when a submodule gains a public name
  the root does not re-export, when `__all__` names something the root cannot
  hand over, when two submodules export the same name (which would make the
  root's meaning depend on import order), and when a re-export loses its `as`
  form.

- **`ActionSheet.on_dismiss`** — the dismissal contract its siblings already had.
  An action sheet is presented modally, so a renderer reports the scrim tap and
  the Escape key; there was nowhere to send that, so a sheet whose actions did
  not close it trapped the reader. That got worse once a renderer started
  trapping focus inside modal overlays, which the web client now does.

### Fixed

- **`mkdocs build --strict` was already failing before this release**, on a
  relative link from the English reference page to a generated directory
  (`../reference/`), which MkDocs reports as unrecognized. The English page now
  points at the generated reference with an absolute URL — there is one generated
  page, not a translated pair, because the docstrings are English either way.

- **`Tween`'s docstring used a `Type Args:` section**, which griffe reads as a
  parameter list and then reports as not appearing in the signature. It only
  surfaced now because `Tween` was one of the symbols the root did not
  re-export, so the reference never rendered it.

### Docs

- Every example in the docs imports from the root (240 import statements
  rewritten), and the three places that told the reader to import from a
  subpackage now say the opposite, because the reason for that advice is gone.

## [0.12.0] - 2026-08-21

### Added

- **`App.theme` finally reaches the components the view builds.** It existed
  and was inert: every themed component declares `theme` with a baseline
  default factory, `build` knew nothing about the app, and nothing connected
  the two. An app that generated a brand palette with `Theme.from_seed` still
  rendered Material-purple buttons, because a component resolves its colors at
  **construction** and writes them into its style. Measured in a real Mode B
  app: `--tw-primary` was the brand slate on `:root` while the button computed
  `rgb(88, 71, 133)`.

  `theme.current_theme()` and `theme.use_theme(theme)` are the connection.
  `App._build` installs the app's theme around the view call — which is when
  components are constructed — and the 46 component fields now default to
  `current_theme` instead of a fresh baseline. No call site changes, no
  signature changes: an app sets `App(theme=...)` and its palette is what the
  tree wears.

  Outside a build `current_theme()` answers the baseline, so a widget built in
  a test, a script or a REPL behaves exactly as before. A theme passed
  explicitly still wins. The variable is a `ContextVar`, so two server
  sessions building concurrently never see each other's palette, and the token
  is reset in a `finally` — a view that raises cannot poison the next build.

## [0.11.0] - 2026-07-09

### Added

- **`CameraPreview` streams frames** — a new `on_frame` handler + `frame_interval_ms`
  throttle. When wired, the device attaches a CameraX `ImageAnalysis` stage and
  invokes the handler with a `CameraFrameEvent` (`width`/`height`/`data` base64 RGB
  /`rotation`) at most every `frame_interval_ms`, so an app can run on-device
  inference on the live feed (rebuild the array with `tempestroid.vision.frame_array`).
  `CameraFrameEvent` is a new exported event.

## [0.10.0] - 2026-07-09

### Added

- **`button_label` on `ImagePicker` / `DocumentPicker`.** The picker button's
  caption was hardcoded (`"Choose image"` / `"Choose document"`), so a
  non-English app could not localise it. A new `button_label` field (defaulting
  to the previous English text, so existing apps are unchanged) feeds the inner
  `FilePicker` label — e.g. `ImagePicker(button_label="Selecionar da galeria")`.

## [0.9.1] - 2026-07-08

### Fixed

- **Image/Document/Result pickers now run an `async` `on_pick`.** The internal
  `_on_uri` adapter that bridges a picker's typed `on_select` to the caller's
  `on_pick(uri)` **discarded the handler's return value**. When `on_pick`
  returned a coroutine (an `async def`, the common case for "load the picked
  file then do work"), the event dispatcher — which awaits a handler's returned
  coroutine (`iscoroutine(result) → await`) — received `None`, so the coroutine
  was never awaited: the picker fired, the callback ran, but the awaited work
  (e.g. loading + analyzing the picked image) silently never happened and no
  error surfaced. The adapter now **returns** `handler(event.uri)`, so a
  coroutine propagates and is awaited. Affects `ImagePicker`, `DocumentPicker`,
  and `ResultView`. (A synchronous `on_pick` is unaffected.)

## [0.9.0] - 2026-07-04

### Added

- **HTML/SSR escape-hatch fields on the `Widget` base — `tag` and `attrs`.** Every
  widget now carries two optional renderer-hint fields for the upcoming HTML/SSR
  leaf renderer (`tempestweb`): `tag: str | None` overrides the semantic HTML
  element emitted (e.g. `"nav"`, `"section"`, `"article"`, `"h1"`), and
  `attrs: dict[str, str]` supplies arbitrary HTML attributes (`hx-*`, `id`,
  `class`, `data-*`, `aria-*`). They follow the existing
  `semantics`/`focusable`/`focus_order` precedent: honored by the web renderer,
  ignored by the native renderers (Qt/Compose). Both flow through `build()` into
  the IR node `props` automatically (no reconciler special-casing), so `diff()`
  reacts to `tag`/`attrs` changes like any other prop. Fully additive and
  backward-compatible: `tag` defaults to `None` and `attrs` to an empty dict, so
  every existing widget and IR node is unchanged in behavior.

## [0.8.2] - 2026-06-25

### Fixed

- **A clickable `Rating` now renders bare stars instead of filled pills.** Each
  tappable star lowered to a `Button` with no explicit variant, inheriting the
  `SOLID` default — so a renderer that paints the variant fill (e.g. the web
  Material 3 base) drew the role color over the ★/☆ glyph, turning the stars into
  solid pills. The clickable star is now an icon-forward `GHOST` button with an
  explicitly transparent fill, so the glyph reads as a bare star on every
  renderer. Display-only `Rating` (no `on_rate`) was already a plain `Text` glyph
  and is unchanged.

## [0.8.1] - 2026-06-20

### Fixed

- **`ConfidenceBadge` now uses the `SUBTLE` badge variant** (tonal container pair)
  instead of `SOLID`, so a high/medium-confidence pill clears WCAG-AA — the
  `SOLID` white-on-saturated-status treatment failed AA (success ~3.02,
  warning ~4.0). Consistency with the H4 A1 status-color decision.

## [0.8.0] - 2026-06-20

### Added

- **H6 research / data-science kit** (Trilho H, phase H6) — the components an
  academic researcher needs to show an ONNX / `ort-vision-sdk` result end to end.
  Every new component lowers to **existing** primitives (composition) or to a
  `Canvas` draw-command list (charts / overlays) — **no new `Style` field**
  (`len(Style.model_fields)` stays 41), **no new variant resolver** and **no new
  `Canvas` draw command**. Fully additive and backward-compatible: every existing
  call site and explicit `style=` keeps working. New module
  `tempest_core/components/research.py`, re-exported from `tempest_core`.
  - **`ChartSeries` / `DetectionBox` (value models).** `ChartSeries`
    (`points` + `label` + optional `color_scheme`) is the chart data unit so a
    chart can plot several named, individually-colored series; `DetectionBox`
    (normalized `[0, 1]` `xyxy` + `name` + `conf`) is resolution-independent and
    multiplied by the canvas size at draw time. The engine takes **no**
    `ort-vision-sdk` dependency — a `Detection` → `DetectionBox` adapter lives on
    the tempestroid side.
  - **`confidence_scheme(conf, *, high=0.8, mid=0.5)`.** The traffic-light helper
    mapping a confidence score to `"success"` / `"warning"` / `"error"`.
  - **`MetricCard` / `StatCard`.** A dashboard metric — the H3 `Card` surface
    wrapping the H4 `Stat` block, with an optional trailing slot. `StatCard` is a
    compact (`filled`) preset of `MetricCard`.
  - **`ConfidenceBadge`.** The H4 `Badge` colored by `confidence_scheme` and
    labelled as a rounded percentage.
  - **`LineChart` / `BarChart`.** Charts drawn over the E7 `Canvas`: a line series
    is `MoveTo` + a run of `LineTo` + one `StrokeCmd` (there is no `DrawLine`); a
    bar is a `DrawRect` + a `FillCmd`; axes/gridlines are strokes and y-tick
    labels are right-aligned `DrawText` (the baseline-anchored command has no
    align field, so the anchor is shifted left by an estimated text width). The
    emitted command list is **deterministic** for fixed input (conformance-pinnable).
    `BarChart` also accepts a plain `values: list[float]` (+ `labels`).
  - **`DetectionOverlay`.** A `Stack` of a base `Image` (`fit=COVER`) and a
    `Canvas` that draws each detection box (`DrawRect` + `StrokeCmd`, colored by
    `confidence_scheme(box.conf)`) plus a filled-background `"{name} {conf:.0%}"`
    caption.
  - **`ResultView`.** The image-picker → result flow: an `ImagePicker` over an
    optional `result` widget slot (the app owns inference + builds the result).

### Changed

- **`DataTable` skin** (H6) — reads its header / zebra / divider colors from the
  theme tokens (no hard-coded hexes) and gains **app-driven** sort + pagination,
  mirroring the E1 list pattern (the component owns no state): new
  `sort_column` / `sort_ascending` / `on_sort`, `page` / `page_size` / `on_page`
  + `theme` props. With `page_size` set the table projects the current page slice
  and renders a prev/next pager; the active sort column shows a directional ▲/▼
  arrow; with `on_sort` wired the header cells become tappable buttons. The legacy
  `DataTable(columns=…, rows=…)` / `sortable=True` call sites still work.
- **`Calendar` / `Clock` skin** (H6) — migrated their hard-coded
  `components/base.py` hexes (`ACCENT` / `MUTED` / `ON_SURFACE` / `ON_MUTED` /
  `SURFACE`) to `theme.color(ColorRole.*)`, adding a `theme` (+ optional
  `color_scheme`) prop. Backward-compatible defaults — but the default look now
  follows the **M3 light** theme rather than the previous restrained dark palette
  (a visual shift for call sites that did not pass a `style`/`theme`).

## [0.7.0] - 2026-06-20

### Added

- **H5 styled navigation kit** (Trilho H, phase H5) — the navigation half of the
  design system. A pure **skin pass**: the navigation components migrate their
  hard-coded `components/base.py` hexes (`SURFACE` / `ACCENT` / `MUTED` /
  `ON_SURFACE` / …) to Material 3 theme tokens, reusing the **existing** variant
  resolvers — **no new resolver, no new enum and no new `Style` field**
  (`len(Style.model_fields)` stays 41; elevation rides the H3 elevation→`Shadow`
  mapping). Fully additive and backward-compatible: every existing call site and
  explicit `style=` keeps working.
  - **`Tabs` (new component).** A tab strip whose active tab carries an
    **underline indicator** — a thin bottom `SideBorder` in the accent role
    (existing `Border` / `SideBorder` fields). The strip is a
    `resolve_surface_variant` surface; each tab is a `resolve_variant` (GHOST)
    text; the active tab takes the `color_scheme` role color. Mirrors `NavBar`'s
    lowering and select-event shape. Re-exported from the package root and
    `tempest_core.components`. It is a `Component` (lowers to primitives), so it
    is **not** an IR leaf and stays out of `WIDGET_TYPES`.
  - **`AppBar` / `Footer` / `CollapsingAppBar`** (`components/bars.py`) — gain
    `variant` (CardVariant, default `ELEVATED`) / `color_scheme` (`"neutral"`) /
    `elevation` / `theme` / `media`; the bar surface (background + elevation
    shadow + tinted container) resolves via `resolve_surface_variant`, the title/
    content color is the resolved surface content. `CollapsingAppBar` keeps its
    height/font collapse derivation verbatim (only recolored) and its legacy
    `background` escape hatch still wins.
  - **`Header`** (`components/bars.py`) — tokens-only: the band fills with
    `SURFACE_VARIANT`, the title/subtitle read `ON_SURFACE` / `ON_SURFACE_VARIANT`,
    spacing/typography from the theme; an optional `color_scheme` tints the title.
  - **`Sidebar` / `Drawer`** (`components/layout.py`, `components/menu.py`) — the
    panel surface resolves via `resolve_surface_variant` (`color_scheme="neutral"`
    default); width / open behavior unchanged.
  - **`Scaffold`** (`components/layout.py`) — `background` ← `theme.color(BACKGROUND)`;
    gains a `theme` input. Tokens-only.
  - **`NavBar`** (`components/navigation.py`) — the bar is a
    `resolve_surface_variant` surface; the active item is an accent pill via
    `resolve_badge_variant` (SOLID, `color_scheme`); inactive items are a
    `resolve_variant` (GHOST, neutral) treatment. Gains `color_scheme`
    (`"primary"`) / `size` / `theme` / `media`; `on_select` / `active` wiring
    unchanged.
  - **`SearchBar`** (`components/fields.py`) — the inner `Input` style resolves
    via `resolve_field_variant`; the outer pill via `resolve_surface_variant`; the
    clear button lowers to an `IconButton` (the curated `Icons.X` glyph, GHOST).
    Gains `field_variant` / `color_scheme` / `size` / `theme` / `media`.
  - **`Breadcrumb`** (`components/navigation.py`) — migrates `ACCENT` / `ON_SURFACE`
    / `ON_MUTED` to theme roles; the link crumb resolves a `resolve_variant` (LINK)
    style. Gains `color_scheme` / `theme` / `media`.
  - **`Burger`** (`components/menu.py`) — re-lowers to an `IconButton`
    (`Icons.MENU`, GHOST, `color_scheme` / `theme`), reusing `resolve_variant` and
    the icon system. The `glyph` prop is kept as a **deprecated** backward-compat
    fallback.

## [0.6.0] - 2026-06-20

### Added

- **H4 styled data-display & feedback kit** (Trilho H, phase H4) — the
  data-display/feedback half of the design system. Fully additive and
  backward-compatible; **no new `Style` field** (`len(Style.model_fields)` stays
  41) — status flows through `color_scheme`, not a `Style` field.
  - **Status color families (H4a).** Three new Material 3 role *families* —
    `success` / `warning` / `info` — added to the token model:
    - 12 new `ColorRole` members (`SUCCESS`/`ON_SUCCESS`/`SUCCESS_CONTAINER`/
      `ON_SUCCESS_CONTAINER`, same for `WARNING` and `INFO`).
    - 16 new `ColorScheme` fields for those roles. They default to `None` and a
      `model_validator` back-fills any left unset from the matching `error` role,
      so every pre-H4 `ColorScheme(...)` constructor and pinned scheme JSON keeps
      validating.
    - Fixed semantic seeds beside `_DEFAULT_ERROR_SEED`: `_DEFAULT_SUCCESS_SEED`
      (`#16a34a` green), `_DEFAULT_WARNING_SEED` (`#d97706` amber),
      `_DEFAULT_INFO_SEED` (`#2563eb` blue), threaded through
      `color_schemes_from_seed` / `_scheme_from_palettes` (light + dark) and
      overridable via `success_seed` / `warning_seed` / `info_seed` on
      `color_schemes_from_seed` / `TokenSet.from_seed` / `Theme.from_seed`.
    - **A1 contrast fix.** A saturated status role on white can fail WCAG-AA
      (verified: success solid = 3.02, warning = 4.0). The subtle status surfaces
      therefore use the **container** treatment (`*_container` / `on_*_container`,
      ~13.7 contrast), not the raw role on white. Tests assert AA on the pairs the
      resolvers actually emit for every status scheme, in light and dark.
  - **Resolvers (H4b).** New pure sibling resolvers in `variants.py`, reusing the
    H1 helpers (`_scheme_roles`, `_CONTAINER_ON_ROLE`, `_apply_state`,
    `resolve_size`):
    - `BadgeVariant` enum (`SOLID`/`SUBTLE`/`OUTLINE`) +
      `resolve_badge_variant(*, variant, size, color_scheme, theme, state,
      platform_dark_mode, media) -> Style` + `resolve_badge_variant_states` +
      `BADGE_DENSITY`. Solid → role + on-role; subtle → container + on-container
      (AA-safe); outline → transparent + role border. Pill radius, compact
      padding, label-scale font.
    - `AlertVariant` enum (`SUBTLE`/`SOLID`/`LEFT_ACCENT`/`TOP_ACCENT`) +
      `resolve_alert_variant(*, variant, color_scheme="info", theme, padding_step,
      radius_step, platform_dark_mode, media) -> Style` (stateless, like a
      surface). Subtle (default) → container pair; solid → role pair; left/top
      accent → subtle fill + a 4px directional `SideBorder` in the saturated role
      (the renderers mirror the physical side under RTL).
    - ProgressBar/Spinner reuse the slider-track look; SegmentedControl reuses
      `resolve_variant` (active = solid, rest = ghost); Rating reads the role
      directly — no new resolvers added for those.
    - `VALID_COLOR_SCHEMES` widened to include `success` / `warning` / `info`.
  - **Components (H4c).**
    - New `Alert` (icon glyph + title + body + optional dismiss; the block
      sibling of `Banner`, via `resolve_alert_variant`), `Stat` (label + value +
      status-tinted up/down delta), `ProgressStepper` (wizard/progress stepper
      with active/done/pending step colors from tokens — named to avoid colliding
      with the numeric `Stepper`), and `Tag` (a closed, non-selectable `Chip`
      preset using the subtle badge).
    - Re-themed (dropped hard-coded hexes, resolve from theme): `Badge`
      (`resolve_badge_variant` + `variant`/`size`/`color_scheme`; legacy `tone`
      mapped onto `color_scheme`), `Banner` (`resolve_alert_variant` + legacy
      `tone`), `Avatar` (`color_scheme` → container pair), `EmptyState` (muted
      tokens + theme spacing), `SegmentedControl` (`resolve_variant`), `Rating`
      (`color_scheme` → star role), `Chip` (`resolve_badge_variant`).
    - `color_scheme` prop added to `ProgressBar` / `Spinner` / `Tooltip` /
      `Skeleton` (the renderers paint the accent; the engine carries the prop).
  - New public surface re-exported from `style.py`, `variants.py`,
    `components/__init__.py` and the package root `tempest_core/__init__.py`
    (+ `__all__`).

## [0.5.0] - 2026-06-20

### Added

- **H3 styled surface & layout kit** (Trilho H, phase H3) — the surface/layout
  half of the design system, anchored on a new pure resolver and a new variant
  enum, fully additive and backward-compatible:
  - `CardVariant` enum (`style.py`): `ELEVATED` (surface bg + elevation shadow,
    no border), `FILLED` (surface-variant bg, no shadow/border), `OUTLINED`
    (surface bg + outline border, no shadow).
  - `resolve_surface_variant(*, variant, color_scheme="neutral", theme,
    elevation=None, padding_step="md", radius_step="md", platform_dark_mode,
    media) -> Style` (`variants.py`) — the H3 sibling of `resolve_variant` for
    the **surface family** (card / surface / panel / accordion header). A surface
    is non-interactive, so there is **no** `state` param and **no** `*_states`
    sibling. `"neutral"` paints with the plain `SURFACE`/`ON_SURFACE` roles; a
    role family (`"primary"`, …) tints with the tonal `*_container` /
    `on_*_container` roles. Padding/radius come from the named token steps.
  - **Elevation → `Shadow`** — Material 3 elevation is realized as a `Shadow`
    mapped from the level (`_ELEVATION_SHADOW`, levels 0–5 → blur/offset, painted
    in `ELEVATION_SHADOW_COLOR`), **not** a new `Style` field. `elevation=`
    overrides the per-variant default level.
  - New components: `Surface` (un-padded themed box the cards build on) and
    `StyledContainer` (token-step padding over the IR `Container`, keeping the
    primitive pure) in `components/surface.py`; `HStack`/`VStack` (SwiftUI-style
    stacks over `Row`/`Column` with a token-step `gap`) in `components/layout.py`.
  - New leaf widget: `Spacer` (a flex spacer baking `grow` into its style;
    registered in `WIDGET_TYPES`/introspection).
- **Themed content components** — `Card` (now `variant`/`color_scheme`/
  `elevation` via `resolve_surface_variant`), `Divider` (M3 `OUTLINE_VARIANT`
  color, token-step thickness), `ListTile` (on-surface theme roles, token
  spacing, Semantics preserved), `Accordion` (themed header surface) and `Grid`
  (token-step `gap`). Every existing call site still works.

### Notes

- **No new `Style` field** — `len(Style.model_fields)` stays `41` (pinned by the
  H1/H2/H3 sentinel + the tempestroid conformance suite).

## [0.4.0] - 2026-06-20

### Added

- **H2 input/action-kit variant API** (Trilho H, phase H2) — three new pure,
  renderer-agnostic resolvers in `variants.py`, each mirroring H1's
  `resolve_variant` and shipping a `*_states` sibling for the per-state table the
  renderers consume:
  - `resolve_field_variant(*, variant, size, color_scheme, theme, state, invalid,
    …) -> Style` (+ `resolve_field_variant_states`) for the **field family** (text
    input, text area, select/dropdown, masked input, autocomplete, pin, date/time
    pickers). Focus-led: the resting treatment is low-emphasis and the
    `color_scheme` role tints only the focus border/caret/label. `invalid=True`
    forces the border/label to the `error` role in every state.
  - `resolve_selection_variant(*, size, color_scheme, theme, state, checked, …) ->
    Style` (+ `resolve_selection_variant_states`) for the **selection family**
    (checkbox, switch). No `variant` (M3 gives one affordance each): emits the
    accent as `color`, an accent fill when `checked`, the outline ring when not,
    and the control-box dimension from `SELECTION_SIZE`.
  - `resolve_slider_variant(*, size, color_scheme, theme, state, …) -> Style` (+
    `resolve_slider_variant_states`) for the **slider family** (slider, range
    slider). No `variant`: the accent active track + thumb, `surface_variant`
    inactive track, and the track thickness from `SLIDER_SIZE`.
- **New `FieldVariant` style enum** (`outline`/`filled`/`flushed`) in `style.py`,
  re-exported from `tempest_core`.
- **New `IconButton` widget** (beside `Button`) — an icon-only button reusing
  `resolve_variant` (defaults to `GHOST`), then pinning `width`/`height` to the
  resolved `min_height` and a circular `radius` (existing `Style` fields only),
  with an accessible `label`. Exposes `state_styles()`.
- **Styled input widgets** — `Input`/`TextArea`/`Dropdown`/`Autocomplete`/
  `MaskedInput`/`PinInput`/`DatePicker`/`TimePicker`/`FilePicker` now accept
  `field_variant`/`size`/`color_scheme`/`theme`/`media` and bake the resolved
  field `Style` (Input passes `invalid=bool(error)`; PinInput forces OUTLINE);
  `Checkbox`/`Switch` accept `size`/`color_scheme`/`theme`/`media` and resolve the
  selection style (passing `checked`); `Slider`/`RangeSlider` resolve the slider
  style. Each exposes `state_styles()`. Backward-compatible: existing calls keep
  working with sensible defaults and an explicit `style=` is merged on top;
  `theme`/`media` stay out of the IR props.
- **Theme-driven Brazilian inputs** — `EmailInput`/`PasswordInput`/`PhoneInput`/
  `CPFInput`/`CNPJInput`/`AddressInput` now accept `color_scheme`/`size`/
  `field_variant`/`theme`/`media` and thread them into the inner field, replacing
  the hard-coded dark hexes with theme-driven resolution (dark mode works); the
  labelled wrapper's label/error colors read from the theme. `EmailInput` keeps
  `mail`, `PasswordInput` stays secure + `lock`.
- **Theme-driven `RadioGroup`** — each row's marker/text color resolves from
  `resolve_selection_variant` against the theme (chosen row = accent, others =
  muted on-surface), keeping the ◉/○ glyphs.
- **Engine-level Material icon aliases** — `MATERIAL_ALIASES` in `icons.py` (common
  Material Symbols name → curated `Icons` glyph, e.g. `photo_camera`→eye,
  `history`→`clock`, `person`→`user`); `icon_path` now consults it so alias
  resolution is renderer-agnostic (both renderers delegate in the H2 PR-2 work).
- Re-exported the new public surface from `tempest_core` (`FieldVariant`,
  `IconButton`, `SELECTION_SIZE`, `SLIDER_SIZE`, `resolve_field_variant`,
  `resolve_field_variant_states`, `resolve_selection_variant`,
  `resolve_selection_variant_states`, `resolve_slider_variant`,
  `resolve_slider_variant_states`); `IconButton` added to the introspection
  `WIDGET_TYPES` catalog.

### Notes

- **No new `Style` field** — every H2 treatment maps onto existing fields
  (`background`/`color`/`border`/`padding`/`radius`/`width`/`height`/`min_height`/
  `font_size`/`font_weight`); track/selection colors land on `color`/`background`.

## [0.3.0] - 2026-06-19

### Added

- **Chakra-style variant API** (Trilho H, phase H1) — a new `variants.py` module
  with `resolve_variant(*, variant, size, color_scheme, theme, state, …) -> Style`,
  the pure, renderer-agnostic resolution that maps the Chakra-ergonomics props
  onto a concrete Material 3 `Style` against the H0 tokens. `resolve_variant_states`
  returns the full per-state style table (default/hover/pressed/disabled/focus) —
  the seam the Qt/Compose renderers consume to apply M3 state layers on real
  pointer/focus events. `resolve_size` resolves a responsive `size` map
  (`{"base": Size.SM, "md": Size.LG}`) against the theme breakpoints + an optional
  `MediaQueryData`. `merge_styles` is a re-validating `Style` merge that keeps
  nested value objects typed.
- **New style enums** in `style.py` — `Variant` (solid/outline/ghost/link),
  `Size` (xs/sm/md/lg) and `ComponentState` (default/hover/pressed/disabled/focus).
- **`Color.blend`/`Color.overlay`/`Color.with_alpha`** — alpha-composite helpers so
  M3 state layers (hover @ 8%, pressed @ 12%, focus, disabled @ 38% content) can be
  computed purely.
- **Styled `Button`** — now accepts `variant` (default `SOLID`), `size` (default
  `MD`, single or responsive map), `color_scheme` (default `"primary"`), plus a
  `theme`/`media`; it resolves its base `Style` via `resolve_variant` (an explicit
  `style` is merged on top) and exposes `state_styles()`. Backward-compatible:
  `Button(label=...)` and a plain `style=` keep working; `Semantics`/`focusable`/
  `focus_order` are preserved. Touch target is held ≥ 48dp for every size; WCAG-AA
  contrast on solid/outline content-vs-fill is preserved by the tokens.
- Re-exported the new public surface from `tempest_core` (`Variant`, `Size`,
  `ComponentState`, `ResponsiveSize`, `resolve_variant`, `resolve_variant_states`,
  `resolve_size`).

## [0.2.0] - 2026-06-19

### Added

- **Material 3 design-token foundation** (Trilho H, phase H0) — a new
  `tokens.py` module with the typed, frozen token model: `TonalPalette` +
  `tonal_palette_from_seed` (deterministic, dependency-free M3 tonal-palette
  generation from a brand seed), `ColorScheme`/`ColorSchemes` +
  `color_schemes_from_seed` (the full M3 color roles for light **and** dark,
  WCAG-AA contrast on every `on_*` role), the systematic scales (`SpacingScale`
  4dp grid, `ShapeScale` radius, `TypographyScale` display/headline/title/body/
  label, `ElevationScale` levels 0-5, `MotionScale` durations + easing),
  `Breakpoints`, and the `TokenSet` bundle (`TokenSet.from_seed` /
  `default_tokens`).
- **`Theme` resolves tokens** — `Theme` now carries a `TokenSet` (default M3
  seeded from the reference purple) and exposes `Theme.from_seed`,
  `scheme`/`color`/`space`/`radius`/`typography`/`elevation`, and `resolve_ref`
  /`resolve_style`. `TokenRef` is the **Style ⟷ token seam**: a style field can
  carry a token reference (`TokenRef.color("primary")`, `TokenRef.radius("lg")`,
  …) that `Theme.resolve_style` resolves into a concrete, frozen `Style` before
  the diff. Additive and backward-compatible — raw `Style`/`Theme` values keep
  working unchanged; the legacy flat color fields remain.
- Re-exported the new public surface from `tempest_core` (`TokenSet`,
  `TokenRef`, `TonalPalette`, `ColorScheme`/`ColorSchemes`, `ColorRole`, the
  scale classes, `default_tokens`, `tonal_palette_from_seed`,
  `color_schemes_from_seed`).

## [0.1.0] — 2026-06-11

First public release. The renderer-agnostic UI core shared across the tempest
stack — extracted so consumers depend on a published package instead of vendoring
a copy.

### Added

- **IR + reconciler**: `build` / `diff` (and `build_scene` / `diff_scene` for the
  overlay layer), the `Node` / `Patch` model, and `App` state with a coalesced
  rebuild loop.
- **Typed style model**: `Style`, `Color`, `Edge`, gradients, shadows, borders,
  and transitions — no CSS cascade, inline-typed.
- **Widgets & components**: layout (Column/Row/Container/Stack), text, button,
  inputs, checkbox, lists (LazyColumn/Row/Grid), overlays, gestures, media, plus
  the composed component set (cards, forms, fields, tables, BR inputs, …).
- **Cross-cutting helpers**: animation, i18n (`translate`), navigation
  (`Route`/`NavStack`/`routes_from_path`), theme, validators (CPF/CNPJ/email/
  phone), icons, devices.
- No platform-coupled code (no Qt, JNI, Android, or DOM) — imports cleanly under
  CPython, Pyodide and a headless server. Only hard dependency: `pydantic>=2`.

### Notes

- Gate mirrors tempestroid: ruff (E/F/I/UP/B/Q/ANN/D + google docstrings),
  pyright strict, pytest — all green.
- Consumed by [`tempestweb`](https://pypi.org/project/tempestweb/); tempestroid's
  own migration onto this package is in progress.
