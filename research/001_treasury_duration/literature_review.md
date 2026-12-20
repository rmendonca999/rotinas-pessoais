# Research 001 — US Treasury Duration Risk Premium
## Revisão direcionada da literatura

| Campo | Valor |
|---|---|
| Projeto | Fundo Novo — Research 001 |
| Documento | `literature_review.md` |
| Versão | 1.0 |
| Data | 2026-12-20 |
| Status | Entregue junto com o protocolo v1.0-draft para aprovação |

### Como as referências foram verificadas

- **[V-DOI]**: o DOI foi resolvido via `doi.org` **e** os metadados (autores, título, periódico, volume, páginas) foram conferidos via API do Crossref em 2026-12-20. Durante essa checagem, 11 DOIs que eu havia escrito de memória apontavam para outros artigos e foram corrigidos; por isso nenhum DOI desta lista vem de memória.
  Quando o Crossref só informa a página inicial, a referência traz “ff.”.
- **[V-WEB]**: documento acessado ou confirmado por busca web nesta sessão (link indicado).
- **[V-TXT]**: li o texto do documento nesta sessão (caso do livro *Exponential Wealth*, cap. 7–8).
- **[V-SEC]**: citação confirmada apenas por fontes secundárias (sem DOI ou link do editor localizado). Precisa ser conferida no original antes de citar resultados específicos.
- Não atribuo a nenhum trabalho um resultado numérico que eu não tenha lido nesta sessão. Quando descrevo uma conclusão “de conhecimento geral” sobre um artigo, marco como **(síntese — conferir no original)**.

---

## 1. Por que existiria um prêmio de duration? Arcabouço teórico

### 1.1 Hipótese das expectativas (EH) e suas violações

Pela EH pura, yields longos são médias das taxas curtas esperadas, mais um prêmio constante (zero na versão estrita). Se a EH estrita valesse, o retorno excedente esperado de títulos longos sobre o caixa seria zero. Nesse caso, o “prêmio de duration” só apareceria nos dados por acaso, por surpresas de juros.

- Fama, E. F. (1984). *The information in the term structure*. JFE 13(4), 509–528. https://doi.org/10.1016/0304-405X(84)90013-8 [V-DOI]
- Fama, E. F. (1984). *Term premiums in bond returns*. JFE 13(4), 529–546. https://doi.org/10.1016/0304-405x(84)90014-x [V-DOI]
- Fama, E. F. & Bliss, R. R. (1987). *The Information in Long-Maturity Forward Rates*. AER 77(4), 680–692. [V-SEC — sem DOI; JSTOR]
- Stambaugh, R. F. (1988). *The information in forward rates*. JFE 21(1), 41–70. https://doi.org/10.1016/0304-405X(88)90031-1 [V-DOI]
- Campbell, J. Y. & Shiller, R. J. (1991). *Yield Spreads and Interest Rate Movements: A Bird's Eye View*. RES 58(3), 495ff. https://doi.org/10.2307/2298008 [V-DOI]
- Campbell, J. Y. (1995). *Some Lessons from the Yield Curve*. JEP 9(3), 129–152. https://doi.org/10.1257/jep.9.3.129 [V-DOI]
- Shiller, R. J. (1979). *The Volatility of Long-Term Interest Rates and Expectations Models of the Term Structure*. JPE 87(6), 1190–1219. https://doi.org/10.1086/260832 [V-DOI]
- Bekaert, G., Hodrick, R. J. & Marshall, D. A. (1997). *On biases in tests of the expectations hypothesis of the term structure of interest rates*. JFE 44(3), 309–348. https://doi.org/10.1016/S0304-405X(97)00007-X [V-DOI]
- Bekaert, G., Hodrick, R. J. & Marshall, D. A. (2001). *Peso problem explanations for term structure anomalies*. JME 48(2), 241–270. https://doi.org/10.1016/s0304-3932(01)00075-7 [V-DOI]

**Síntese (conferir no original):** a literatura rejeita sistematicamente a EH estrita nos EUA no pós-guerra. A inclinação da curva e os forwards preveem excess returns, e não apenas mudanças futuras das taxas curtas. Bekaert, Hodrick e Marshall alertam para vieses de pequena amostra e para *peso problems*. Os dois pontos são relevantes para nós: uma amostra histórica dominada por poucos regimes pode produzir prêmios realizados muito diferentes do esperado.

**Implicação para o protocolo:** a EH estrita é a hipótese nula natural para H1. Como, porém, não pretendemos fazer *timing*, o que importa é a média incondicional do prêmio, não a sua previsibilidade.

### 1.2 Preferência por liquidez, habitat preferido e segmentação

- Culbertson, J. M. (1957). *The Term Structure of Interest Rates*. QJE 71(4), 485ff. https://doi.org/10.2307/1885708 [V-DOI]
- Modigliani, F. & Sutch, R. (1966). *Innovations in Interest Rate Policy*. AER 56(1/2), 178–197. [V-SEC]
- Greenwood, R. & Vayanos, D. (2014). *Bond Supply and Excess Bond Returns*. RFS 27(3), 663–713. https://doi.org/10.1093/rfs/hht133 [V-DOI]
- Vayanos, D. & Vila, J.-L. (2021). *A Preferred-Habitat Model of the Term Structure of Interest Rates*. Econometrica 89(1), 77–112. https://doi.org/10.3982/ECTA17440 [V-DOI]
- Greenwood, R., Hanson, S. G., Stein, J. C. & Sunderam, A. (2023). *A Quantity-Driven Theory of Term Premia and Exchange Rates*. QJE 138(4), 2327–2389. https://doi.org/10.1093/qje/qjad024 [V-DOI]
- Domanski, D., Shin, H. S. & Sushko, V. (2017). *The Hunt for Duration: Not Waving but Drowning?* IMF Economic Review 65(1), 113–153. https://doi.org/10.1057/s41308-016-0026-9 [V-DOI]
- Greenwood, R. & Vissing-Jorgensen, A. (2018). *The Impact of Pensions and Insurance on Global Yield Curves*. SSRN WP. https://doi.org/10.2139/ssrn.3196068 [V-DOI]
- Hanson, S. G. (2014). *Mortgage convexity*. JFE 113(2), 270–299. https://doi.org/10.1016/j.jfineco.2014.05.002 [V-DOI]

**Síntese (conferir no original):** nesses modelos, investidores com habitat preferido (fundos de pensão, seguradoras, bancos) e arbitradores com capital de risco limitado fazem a oferta líquida de duration afetar o prêmio. A demanda de seguradoras e fundos de pensão por duration longa, para casar passivos, pode *comprimir* o prêmio no extremo longo. Hanson (2014) mostra que a convexidade negativa das MBS gera demanda/oferta de duration variável no tempo.

**Implicação:** dá fundamento econômico, independente do backtest, para H3: o prêmio por unidade de risco não precisa ser monotônico na maturidade e pode ser menor no extremo longo.

### 1.3 Aversão à alavancagem (leverage aversion)

- Black, F. (1972). *Capital Market Equilibrium with Restricted Borrowing*. J. Business 45(3), 444ff. https://doi.org/10.1086/295472 [V-DOI]
- Frazzini, A. & Pedersen, L. H. (2014). *Betting against beta*. JFE 111(1), 1–25. https://doi.org/10.1016/j.jfineco.2013.10.005 [V-DOI]
- Asness, C. S., Frazzini, A. & Pedersen, L. H. (2012). *Leverage Aversion and Risk Parity*. FAJ 68(1), 47–59. https://doi.org/10.2469/faj.v68.n1.1 [V-DOI]

**Síntese (conferir no original):** investidores que não podem ou não querem se alavancar buscam risco comprando ativos de beta/duration alta. Isso encarece esses ativos e reduz o retorno ajustado ao risco deles. Frazzini e Pedersen (2014) incluem evidência em Treasuries ordenados por maturidade, consistente com Sharpe decrescente na maturidade. **Esse é exatamente o mecanismo de H2/H3, e a evidência deles é anterior a este estudo** (ver §10, contaminação).

**Implicação:** a vantagem do segmento intermediário depende de o fundo conseguir aplicar alavancagem, via futuros, a custo próximo do caixa. O mecanismo deixa de valer para quem não tem acesso a alavancagem barata. Por isso testamos custos de financiamento e de margem (seção 12 do protocolo).

### 1.4 Prêmio de risco de consumo/inflação e o sinal do prêmio

- Wachter, J. A. (2006). *A consumption-based model of the term structure of interest rates*. JFE 79(2), 365–399. https://doi.org/10.1016/j.jfineco.2005.02.004 [V-DOI]
- Piazzesi, M. & Schneider, M. (2007). *Equilibrium Yield Curves*. NBER Macroeconomics Annual 21, 389–472. https://doi.org/10.1086/ma.21.25554958 [V-DOI]
- Rudebusch, G. D. & Swanson, E. T. (2012). *The Bond Premium in a DSGE Model with Long-Run Real and Nominal Risks*. AEJ: Macro 4(1), 105–143. https://doi.org/10.1257/mac.4.1.105 [V-DOI]
- Wright, J. H. (2011). *Term Premia and Inflation Uncertainty: Empirical Evidence from an International Panel Dataset*. AER 101(4), 1514–1534. https://doi.org/10.1257/aer.101.4.1514 [V-DOI]
- Duffee, G. R. (2018). *Expected Inflation and Other Determinants of Treasury Yields*. JF 73(5), 2139–2180. https://doi.org/10.1111/jofi.12700 [V-DOI]
- Campbell, J. Y., Sunderam, A. & Viceira, L. M. (2017). *Inflation Bets or Deflation Hedges? The Changing Risks of Nominal Bonds*. Critical Finance Review 6(2), 263–301. https://doi.org/10.1561/104.00000043 [V-DOI]
- Campbell, J. Y., Pflueger, C. & Viceira, L. M. (2020). *Macroeconomic Drivers of Bond and Equity Risks*. JPE 128(8), 3148–3185. https://doi.org/10.1086/707766 [V-DOI]
- Campbell, J. Y. & Viceira, L. M. (2001). *Who Should Buy Long-Term Bonds?* AER 91(1), 99–127. https://doi.org/10.1257/aer.91.1.99 [V-DOI]
- Campbell, J. Y. & Viceira, L. M. (2002). *Strategic Asset Allocation*. Oxford UP. https://doi.org/10.1093/0198296940.001.0001 [V-DOI, resolve; metadados Crossref indisponíveis]

**Síntese (conferir no original):** o sinal do prêmio de duration depende da covariância entre retornos de bonds e o estado da economia.
- Quando a inflação é o risco dominante (choques de oferta, credibilidade monetária baixa), bonds nominais perdem nos estados ruins. Correlação ação–bond positiva implica prêmio positivo e alto (ex.: anos 1970–80).
- Quando o risco dominante é de demanda/deflação e a credibilidade monetária é alta, bonds viram hedge. Correlação negativa implica prêmio baixo ou até negativo (ex.: ~2000–2020).
- Wright (2011) relaciona a queda do term premium internacional à queda da incerteza inflacionária.
- Para um investidor de longo prazo, Campbell e Viceira (2001) tratam o título longo indexado como o ativo “sem risco”. Nominais longos só cumprem esse papel quando a inflação é estável.

**Implicação:** H1 deve admitir que o prêmio esperado varia no tempo e pode ficar perto de zero, ou negativo, em regimes de “bond como hedge”. Isso entra na seção de regimes e motiva a separação ex ante × realizado (H5).

### 1.5 Estimativas de term premium (modelos)

- Adrian, T., Crump, R. K. & Moench, E. (2013). *Pricing the term structure with linear regressions*. JFE 110(1), 110–138. https://doi.org/10.1016/j.jfineco.2013.04.009 [V-DOI]. Dados ACM: https://www.newyorkfed.org/research/data_indicators/term-premia-tabs [V-WEB; arquivo baixado e inspecionado, cobertura diária 1961-06-14 a 2026-12-17]
- Kim, D. H. & Wright, J. H. (2005). *An Arbitrage-Free Three-Factor Term Structure Model and the Recent Behavior of Long-Term Yields and Distant-Horizon Forward Rates*. FEDS 2005-33. https://doi.org/10.17016/FEDS.2005.33 [V-DOI]. Dados: https://www.federalreserve.gov/data/yield-curve-tables/feds200533.csv [V-WEB; cobertura 1990-01-02 a 2026-12-11]
- Kim, D. H. & Orphanides, A. (2005). *Term Structure Estimation with Survey Data on Interest Rate Forecasts*. FEDS 2005-48. https://doi.org/10.17016/feds.2005.48 [V-DOI]
- Gürkaynak, R. S. & Wright, J. H. (2012). *Macroeconomics and the Term Structure*. JEL 50(2), 331–367. https://doi.org/10.1257/jel.50.2.331 [V-DOI]

**Cuidado metodológico:** term premia de modelos afins dependem do número de fatores, da amostra de estimação e de restrições (ex.: uso de surveys). Diferentes modelos podem divergir em centenas de bps em certos períodos. No protocolo, o ACM e o KW entram só como diagnóstico ex ante, nunca como “prêmio observado”.

### 1.6 Previsibilidade dos excess returns (relevante só como contexto)

- Cochrane, J. H. & Piazzesi, M. (2005). *Bond Risk Premia*. AER 95(1), 138–160. https://doi.org/10.1257/0002828053828581 [V-DOI]
- Ludvigson, S. C. & Ng, S. (2009). *Macro Factors in Bond Risk Premia*. RFS 22(12), 5027–5067. https://doi.org/10.1093/rfs/hhp081 [V-DOI]
- Cieslak, A. & Povala, P. (2015). *Expected Returns in Treasury Bonds*. RFS 28(10), 2859–2901. https://doi.org/10.1093/rfs/hhv032 [V-DOI]
- Duffee, G. R. (2011). *Information in (and not in) the Term Structure*. RFS 24(9), 2895–2934. https://doi.org/10.1093/rfs/hhr033 [V-DOI]
- Bauer, M. D. & Hamilton, J. D. (2018). *Robust Bond Risk Premia*. RFS 31(2), 399–448. https://doi.org/10.1093/rfs/hhx096 [V-DOI]
- Fama, E. F. & French, K. R. (1989). *Business conditions and expected returns on stocks and bonds*. JFE 25(1), 23–49. https://doi.org/10.1016/0304-405X(89)90095-0 [V-DOI]

**Síntese (conferir no original):** há forte evidência *in-sample* de prêmios variáveis no tempo. Bauer e Hamilton (2018) mostram, porém, que boa parte da evidência de “fatores ocultos” perde força com inferência robusta a regressores persistentes. **Para este estudo:** o fundo não fará *timing*. Essa literatura importa para (i) interpretar por que o prêmio realizado varia entre regimes e (ii) desconfiar de qualquer regra de rolagem ou dimensionamento que dependa implicitamente de previsibilidade.

---

## 2. Evidência histórica de longo prazo (Camada A)

### 2.1 Ibbotson / SBBI / CFI — *Exponential Wealth* (2026), capítulo 7

- Ibbotson, R. G. & Sinquefield, R. A. (1976). *Stocks, Bonds, Bills, and Inflation: Year-by-Year Historical Returns (1926–1974)*. J. Business 49(1), 11ff. https://doi.org/10.1086/295803 [V-DOI]
- Coleman, T. S., Fisher, L. & Ibbotson, R. G. (1989). *U.S. Treasury Yield Curves, 1926–1988*. Moody's Investors Service. [V-TXT, citado no livro de 2026]
- Coleman, T. S., Fisher, L. & Ibbotson, R. G. (1992). *Estimating the Term Structure of Interest Rates from Data That Include the Prices of Coupon Bonds*. JFI 2(2), 85–116. https://doi.org/10.3905/jfi.1992.408048 [V-DOI]
- Coleman, T. S., Fisher, L. & Ibbotson, R. G. (1993). *Historical U.S. Treasury Yield Curves (1993 Edition)*. Ibbotson Associates / Moody's. [V-TXT, citado no livro]
- **Ibbotson, R. G. (autor), Siegel, L. B. (ed.) (2026). *Exponential Wealth: Centuries of Stock and Bond Returns*. CFA Institute Research Foundation, publicado em 21/09/2026. https://doi.org/10.56227/26.1.26** · página: https://rpc.cfainstitute.org/research/foundation/2026/exponential-wealth-centuries-stocks-bond-returns [V-TXT: li o sumário e os capítulos 7 e 8 a partir do PDF oficial gratuito do editor]
  - **Capítulo 7: “US Treasury Yields and Returns”, de Thomas S. Coleman e Roger G. Ibbotson (p. 115–134).** Capítulo 8: “Treasury Bond Yield and Return Methodology” (p. 135–150), mesmos autores.

**O que o capítulo 7 faz (lido nesta sessão):**
1. Estima curvas forward mensais, de dez/1925 a 2025, a partir dos preços de **todos** os Treasuries da base CRSP. Usa forwards “piecewise twisted” (extensão dos forwards constantes por partes de CFI 1989/1992/1993).
2. Trata explicitamente as peculiaridades históricas que inviabilizam o uso ingênuo de yields antigos:
   - três regimes tributários (parcialmente isentos 1926–1931, isentos 1932–meados de 1941, tributáveis a partir de meados de 1941);
   - **bonds resgatáveis antecipadamente (callable)**, avaliados com uma opção europeia até a data de call em vez de “yield-to-worst”;
   - **“flower bonds”** (resgatáveis ao par para pagamento de imposto sobre herança), incluídos até meados de 1973 e excluídos depois, com costura entre as curvas.
3. Constrói **par bonds sintéticos** de maturidade exata (1M, 3M, 6M, 1, 2, 3, 5, 7, 10, 20 anos e “Long”). O retorno mensal é o de comprar o par bond no fim do mês t e revendê-lo no fim de t+1, reprecificado pela curva de t+1. Esse método captura o *rolldown*, ao contrário de aproximações a partir de yields CMT discretos (o cap. 8 diz isso explicitamente).
4. Decompõe o retorno total em *income return* (yield prometido) e *return in excess of yield* (geométrico). **Atenção: “return in excess of yield” NÃO é retorno excedente sobre o caixa.**

**Números publicados que li (Exhibits 7.1, 7.3 e 7.4; reproduzo poucos, como citação):**
- 1926–2025, retorno composto anual: 3M = 3,52%; 2Y = 4,37%; 5Y = 4,84%; 10Y = 4,97%; 20Y = 4,88%; Long = 4,78%. Desvio-padrão anualizado: 2Y = 2,41%; 5Y = 4,53%; 10Y = 6,68%; 20Y = 9,12%; Long = 10,32%.
- “Return in excess of yield”, composto: ≈ 0 ou levemente positivo até 10Y (+0,29%) e negativo em 20Y (−0,01%) e Long (−0,12%) no período completo. 1925–1980: negativo a partir de 3Y (10Y = −0,98%). 1981–2025: positivo (10Y = +1,86%).
- Os autores falam em “historical horizon premium” de 1,58% (income return de 20Y menos o de 1M).
- O livro ainda introduz os **Ibbotson Equity and Bond Indices**, incluindo os **CFI US Treasury Par Bond Yield and Return Indices** (30D, 3M, 6M, 1Y, 2Y, 3Y, 5Y, 7Y, 10Y, 20Y, Long). Esses índices sucedem o SBBI, descontinuado. **Não encontrei no material lido como licenciar ou baixar as séries mensais.** O livro menciona um “online appendix” com tabelas detalhadas, que não localizei.

**Leitura crítica para o nosso estudo:**
- O retorno composto total deixa de crescer com a maturidade entre 10Y e Long no período completo, enquanto a volatilidade continua subindo. Isso é **consistente com H2/H3**, mas são estatísticas publicadas, não testes. Diferenças de 10–20 bps em 100 anos não são estatisticamente distinguíveis. **Esse conhecimento prévio foi declarado no protocolo (§2) como contaminação.**
- A decomposição deixa claro o papel da trajetória dos yields (H5): a soma dos “returns in excess of yield” é negativa até 1980 e positiva depois.
- A série “Long” muda de maturidade ao longo do tempo (14,5 a 40 anos). Ela não é uma maturidade constante.

### 2.2 Dimson, Marsh e Staunton (DMS) / UBS Yearbook

- Dimson, E., Marsh, P. & Staunton, M. (2002). *Triumph of the Optimists: 101 Years of Global Investment Returns*. Princeton UP. https://doi.org/10.1515/9781400829477 [V-DOI]
- UBS Global Investment Returns Yearbook 2026 (DMS): https://www.ubs.com/global/en/investment-bank/insights-and-data/articles/global-investment-returns-yearbook-2026.html [V-WEB, apenas o release]. O livro de 2026 também traz o capítulo 11, “Global Markets over the Last 126 Years”, de Dimson, Marsh e Staunton [V-TXT, só o sumário].

**Limitação:** os dados anuais DMS por país (bills, bonds longos, desde 1900) exigem licença (módulo de dados via UBS/LBS ou Morningstar). Os números do release não separam bonds e bills dos EUA de forma utilizável.

### 2.3 Outras séries seculares

- Jordà, Ò., Knoll, K., Kuvshinov, D., Schularick, M. & Taylor, A. M. (2019). *The Rate of Return on Everything, 1870–2015*. QJE 134(3), 1225–1298. https://doi.org/10.1093/qje/qjz012 [V-DOI]. Base JST Macrohistory: https://www.macrohistory.net/database/ [V-WEB, acessível]. Retornos anuais de bills e bonds dos EUA desde 1870. A metodologia para bonds usa títulos representativos ou longos e a licença precisa ser conferida.
- McQuarrie, E. F. (2024). *Stocks for the Long Run? Sometimes Yes, Sometimes No*. FAJ 80(1), 12–28. https://doi.org/10.1080/0015198X.2023.2268556 [V-DOI]. Também autor do capítulo 10 de *Exponential Wealth*, “US Stocks and Bonds Before 1926”.
- Swinkels, L. (2019). *Treasury Bond Return Data Starting in 1962*. Data 4(3), 91. https://doi.org/10.3390/data4030091 [V-DOI]. Retorno do 10Y CMT reconstruído desde 1962, validado contra GFD e CRSP; licença CC-BY. Extensões internacionais em https://pure.eur.nl/en/datasets/historical-data-international-monthly-government-bond-returns/ [V-WEB].
- Damodaran, A. — *Historical Returns on Stocks, Bonds and Bills*, anual desde 1928: https://pages.stern.nyu.edu/~adamodar/pc/datasets/histretSP.xls [V-WEB, baixado]. **Limitação:** o retorno do T-bond é calculado a partir do yield do 10Y com fórmula simplificada (bond par de 10 anos reprecificado após 1 ano). É útil como checagem de ordem de grandeza, não como fonte primária.
- Kenneth R. French Data Library — RF mensal desde 1926-07: https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/data_library.html [V-WEB, baixado]. **Quebra de série documentada no próprio arquivo:** até 2024-05 é T-bill de 1 mês da Ibbotson Associates; a partir de 2024-06 é o ICE BofA US 1-Month Treasury Bill Index.

---

## 3. Duration, volatilidade, Sharpe e carry

- Ilmanen, A. (1995). *Time-Varying Expected Returns in International Bond Markets*. JF 50(2), 481–506. https://doi.org/10.1111/j.1540-6261.1995.tb04792.x [V-DOI]
- Ilmanen, A. (2011). *Expected Returns: An Investor's Guide to Harvesting Market Rewards*. Wiley. [V-SEC]
- Koijen, R. S. J., Moskowitz, T. J., Pedersen, L. H. & Vrugt, E. B. (2018). *Carry*. JFE 127(2), 197–225. https://doi.org/10.1016/j.jfineco.2017.11.002 [V-DOI]
- Brooks, J. & Moskowitz, T. J. (2017). *Yield Curve Premia*. Working paper (AQR / Yale). https://conference.nber.org/conf_papers/f96333/f96333.pdf [V-WEB]
- Litterman, R. & Scheinkman, J. (1991). *Common Factors Affecting Bond Returns*. JFI 1(1), 54–61. https://doi.org/10.3905/jfi.1991.692347 [V-DOI]
- Fisher, L. & Weil, R. L. (1971). *Coping with the Risk of Interest-Rate Fluctuations: Returns to Bondholders from Naive and Optimal Strategies*. J. Business 44(4), 408ff. https://doi.org/10.1086/295402 [V-DOI]

**Síntese:**
- (i) A volatilidade do retorno cresce com a duration, mas **menos que proporcionalmente**, porque yields longos variam menos que os curtos (reversão à média das taxas curtas; Shiller 1979; os desvios-padrão do Exhibit 7.1 de CFI mostram isso). Logo, “retorno por unidade de DV01” e “retorno por unidade de volatilidade” podem ordenar os vencimentos de forma diferente. H2 e H3 precisam ser testadas separadamente.
- (ii) Carry e rolldown são medidas ex ante observáveis do retorno esperado sob curva inalterada (Koijen et al. 2018). São a forma mais transparente de separar componente esperado de surpresa (H5).
- (iii) Três fatores (nível, inclinação, curvatura) explicam a maior parte da variação dos retornos (Litterman e Scheinkman 1991). Posições de mesmo DV01 em vencimentos diferentes têm exposições diferentes a inclinação e curvatura.

**Convexidade (teoria):** pela desigualdade de Jensen, títulos mais convexos se beneficiam da volatilidade dos yields. Em equilíbrio, essa vantagem tende a ser precificada por yields mais baixos no extremo longo (“convexity bias”). Logo, convexidade não é almoço grátis. **Não localizei e verifiquei nesta sessão uma referência primária específica sobre convexity bias**. Ficou registrado como pendência; o protocolo trata a convexidade apenas na atribuição (termo de 2ª ordem), não como hipótese.

---

## 4. Correlação ação–bond, regimes macro e All Weather

- Baele, L., Bekaert, G. & Inghelbrecht, K. (2010). *The Determinants of Stock and Bond Return Comovements*. RFS 23(6), 2374–2428. https://doi.org/10.1093/rfs/hhq014 [V-DOI]
- Ilmanen, A. (2003). *Stock-Bond Correlations*. JFI 13(2), 55–66. https://doi.org/10.3905/jfi.2003.319353 [V-DOI]
- Ilmanen, A., Maloney, T. & Ross, A. (2014). *Exploring Macroeconomic Sensitivities: How Investments Respond to Different Economic Environments*. JPM 40(3), 87–99. https://doi.org/10.3905/jpm.2014.40.3.087 [V-DOI]. Também em https://www.aqr.com/Insights/Research/Journal-Article/Exploring-Macroeconomic-Sensitivities [V-WEB]
- Bridgewater Associates (2012). *The All Weather Story*. https://www.bridgewater.com/resources/all-weather-story.pdf [V-WEB: o link está acessível, mas não li o documento inteiro]
- Croushore, D. & Stark, T. (2001). *A real-time data set for macroeconomists*. J. Econometrics 105(1), 111–130. https://doi.org/10.1016/S0304-4076(01)00072-0 [V-DOI]. Philadelphia Fed SPF: https://www.philadelphiafed.org/surveys-and-data/real-time-data-research/spf-historical-data [V-WEB, acessível]

**Implicação:** a filosofia All Weather precisa de ativos com sensibilidades distintas a surpresas de crescimento e de inflação. Bonds nominais têm sensibilidade negativa a surpresas de inflação e positiva a surpresas negativas de crescimento. A força relativa dessas duas sensibilidades mudou entre regimes (CSV 2017; CPV 2020). Por isso H4 compara vencimentos com o mesmo risco, e a classificação de regimes ex post é usada só como diagnóstico.

---

## 5. Futuros de Treasury: entrega, basis, CTD e financiamento

**Documentação oficial CME:**
- CME Group. *Understanding Treasury Futures*. https://www.cmegroup.com/content/dam/cmegroup/markets/interest-rates/files/understanding-treasury-futures.pdf [V-WEB: link localizado; o site da CME bloqueia downloads automatizados deste ambiente (HTTP 403, Akamai), então não li o PDF nesta sessão]
- CME Group. *Treasury Futures Calendar Spreads*. https://www.cmegroup.com/trading/interest-rates/files/treasury-futures-calendar-spreads.pdf [V-WEB, idem]
- CME Group. *Pace of the Roll* (ferramenta e guia). https://www.cmegroup.com/trading/paceoftheroll/user-guide.html e https://www.cmegroup.com/trading/interest-rates/paceoftheroll [V-WEB]. Acompanha diariamente a migração de open interest do contrato vincendo para o seguinte e compara com as ~20 rolagens anteriores.
- CME Group. *CME Group Continuous Price Series* e *Understanding the Price Series*. https://www.cmegroup.com/market-data/cme-group-continuous-price-series.html · https://www.cmegroup.com/market-data/files/understanding-the-price-series.pdf [V-WEB]. Séries Front e Active para Treasuries foram lançadas em 2025 (ex.: ZNCPA, ZBCPA, TNCPA, UBCPA); a Active acompanha o perfil histórico de liquidez da rolagem.
- CME Group. *US Treasury Futures Conversion Factor Lookup Tables*. https://www.cmegroup.com/trading/interest-rates/us-treasury-futures-conversion-factor-lookup-tables.html [V-WEB]
- CBOT: o cupom nocional mudou de 8% para **6% a partir dos contratos de março/2000** (aprovado pelo board em fev/1999 e pela CFTC em 23/03/1999). https://mondovisione.com/news/cbot-to-implement-six-percent-coupon-in-treasury-complex-on-april-23-1999 [V-WEB]
- 3-Year T-Note: listado em 23/03/2009 e relançado (“enhanced”, cesta ampliada) em julho/2020. https://www.cmegroup.com/media-room/press-releases/2009/2/24/cme_group_to_launch3-yearustreasurynotefutures.html · https://www.cmegroup.com/media-room/press-releases/2020/5/04/cme_group_to_introduceenhanced3-yearustreasurynotefutures.html [V-WEB]
- Ultra T-Bond lançado em 2010 e Ultra 10-Year em 2016 (artigo CME sobre o 3Y). **A data exata e a cesta de cada um precisam ser confirmadas no Rulebook CBOT.** [V-WEB parcial]

**Literatura acadêmica:**
- Gay, G. D. & Manaster, S. (1984). *The quality option implicit in futures contracts*. JFE 13(3), 353–370. https://doi.org/10.1016/0304-405x(84)90004-7 [V-DOI]
- Kane, A. & Marcus, A. J. (1986). *Valuation and Optimal Exercise of the Wild Card Option in the Treasury Bond Futures Market*. JF 41(1), 195–207. https://doi.org/10.1111/j.1540-6261.1986.tb04499.x [V-DOI]
- Hemler, M. L. (1990). *The Quality Delivery Option in Treasury Bond Futures Contracts*. JF 45(5), 1565–1586. https://doi.org/10.1111/j.1540-6261.1990.tb03728.x [V-DOI]
- Belton, T. & Burghardt, G. (1993). *Volatility Arbitrage in the Treasury Bond Basis*. JPM 19(3), 69–77. https://doi.org/10.3905/jpm.1993.409447 [V-DOI]
- Burghardt, G. & Belton, T. *The Treasury Bond Basis*, 3ª ed. McGraw-Hill. [V-SEC — referência-padrão de mercado; não verificada nesta sessão]
- Barth, D. & Kahn, R. J. (2021). *Hedge Funds and the Treasury Cash-Futures Disconnect*. OFR Working Paper 21-01. https://www.financialresearch.gov/working-papers/2021/04/01/hedge-funds-and-the-treasury-cash-futures-disconnect/ [V-WEB]. Mostra que, em anos recentes, uma carteira replicante de bills + futuros esteve **sobreprecificada** em relação aos títulos cupom, abrindo espaço para o basis trade. Isso implica que um **comprado em futuros pode render um pouco menos** que o título financiado a repo. Esse é o fundamento de H8 no protocolo.

**Pontos estruturais para a implementação:**
1. O preço futuro acompanha o CTD dividido pelo fator de conversão, menos o carry até a entrega e menos o valor das opções de entrega (qualidade, timing, wild card, end-of-month). Logo, o DV01 do contrato ≈ DV01(CTD)/CF, e ele **salta quando o CTD muda**.
2. Um futuro “10-Year” tem cesta de ~6,5–8 anos de prazo remanescente (o CTD costuma ficar na ponta curta da cesta quando os yields estão abaixo de 6%). Sua duration econômica é **menor** que a de um título CMT de 10 anos. Não presumir equivalência.
3. Para o comprado, o risco de entrega surge pela regra de **alocação das notificações de entrega**: a CBOT atribui as entregas às posições compradas mais antigas a partir do *First Intention Day*, logo após o *First Position Day*. O comprado deve estar fora antes do fim do First Position Day. Ver protocolo §8.2, onde reancoro as datas de rolagem a esse evento.

---

## 6. Rolagem de futuros e fluxos previsíveis

- Bessembinder, H., Carrion, A., Tuttle, L. & Venkataraman, K. (2016). *Liquidity, resiliency and market quality around predictable trades: Theory and evidence*. JFE 121(1), 142–166. https://doi.org/10.1016/j.jfineco.2016.02.011 [V-DOI]
- Mou, Y. (2010). *Limits to Arbitrage and Commodity Index Investment: Front-Running the Goldman Roll*. SSRN WP. https://doi.org/10.2139/ssrn.1716841 [V-DOI]

**Síntese (conferir no original):** fluxos de rolagem grandes e previsíveis podem gerar pressão de preço no spread calendário. Em mercados líquidos e resilientes essa pressão é pequena e transitória; em commodities há evidência de *front-running* do Goldman roll. **Para Treasuries não localizei estudo acadêmico verificado que documente prêmio sistemático de timing da rolagem.** H7 fica, portanto, como exploratória e exige um mecanismo independente: posicionamento de *asset managers* no relatório CFTC TFF (gratuito) e pressão no spread calendário em relação ao valor justo de carry.

---

## 7. Robustez estatística e overfitting

- Newey, W. K. & West, K. D. (1987). Econometrica 55(3), 703ff. https://doi.org/10.2307/1913610 [V-DOI]
- Newey, W. K. & West, K. D. (1994). *Automatic Lag Selection in Covariance Matrix Estimation*. RES 61(4), 631–653. https://doi.org/10.2307/2297912 [V-DOI]
- Hodrick, R. J. (1992). RFS 5(3), 357–386. https://doi.org/10.1093/rfs/5.3.357 [V-DOI] — inferência com horizontes sobrepostos.
- Valkanov, R. (2003). *Long-horizon regressions*. JFE 68(2), 201–232. https://doi.org/10.1016/S0304-405X(03)00065-5 [V-DOI]
- Boudoukh, J., Richardson, M. & Whitelaw, R. F. (2008). *The Myth of Long-Horizon Predictability*. RFS 21(4), 1577–1605. https://doi.org/10.1093/rfs/hhl042 [V-DOI]
- Politis, D. N. & Romano, J. P. (1994). *The Stationary Bootstrap*. JASA 89(428), 1303–1313. https://doi.org/10.1080/01621459.1994.10476870 [V-DOI]
- Politis, D. N. & White, H. (2004). Econometric Reviews 23(1), 53–70. https://doi.org/10.1081/ETC-120028836 [V-DOI]; correção: Patton, Politis & White (2009), 28(4), 372–375. https://doi.org/10.1080/07474930802459016 [V-DOI]
- Ledoit, O. & Wolf, M. (2008). *Robust performance hypothesis testing with the Sharpe ratio*. JEF 15(5), 850–859. https://doi.org/10.1016/j.jempfin.2008.03.002 [V-DOI]
- Lo, A. W. (2002). *The Statistics of Sharpe Ratios*. FAJ 58(4), 36–52. https://doi.org/10.2469/faj.v58.n4.2453 [V-DOI]
- Bailey, D. H. & López de Prado, M. (2014). *The Deflated Sharpe Ratio*. JPM 40(5), 94–107. https://doi.org/10.3905/jpm.2014.40.5.094 [V-DOI]
- Bailey, D. H., Borwein, J., López de Prado, M. & Zhu, Q. J. (2016/2017). *The probability of backtest overfitting*. J. Computational Finance. https://doi.org/10.21314/JCF.2016.322 [V-DOI]
- Harvey, C. R., Liu, Y. & Zhu, H. (2016). *…and the Cross-Section of Expected Returns*. RFS 29(1), 5–68. https://doi.org/10.1093/rfs/hhv059 [V-DOI]
- Moreira, A. & Muir, T. (2017). *Volatility-Managed Portfolios*. JF 72(4), 1611–1644. https://doi.org/10.1111/jofi.12513 [V-DOI]
- Cederburg, S., O'Doherty, M. S., Wang, F. & Yan, X. (2020). *On the performance of volatility-managed portfolios*. JFE 138(1), 95–117. https://doi.org/10.1016/j.jfineco.2020.04.015 [V-DOI]

**Implicação:** usar inferência HAC e bootstrap por blocos; nunca tratar janelas sobrepostas como independentes. Dimensionar por volatilidade é uma escolha de *risco*, e seus supostos ganhos de Sharpe são frágeis fora da amostra (Cederburg et al. 2020). Por isso a normalização por volatilidade entra só como ferramenta comparativa.

---

## 8. Fontes da curva de juros (Camada B)

- Gürkaynak, R. S., Sack, B. & Wright, J. H. (2007). *The U.S. Treasury yield curve: 1961 to the present*. JME 54(8), 2291–2304. https://doi.org/10.1016/j.jmoneco.2007.06.029 [V-DOI]. Dados: https://www.federalreserve.gov/data/yield-curve-tables/feds200628.csv [V-WEB, baixado].
  - **Cobertura medida nesta sessão:** diária de 1961-06-14 a 2026-12-11; zero yields até 7 anos desde 1961, 10 anos desde 1971-08-16, 20 anos desde 1981-07-02, 25–30 anos desde 1985-11-25.
  - **Advertências:** o próprio arquivo diz que não é release estatístico oficial e pode ser revisado. A curva GSW exclui bills e títulos on-the-run e não deve ser usada abaixo de ~1 ano.

---

## 9. Lacunas e itens não verificados

1. Documentos da CME (Understanding Treasury Futures, Rulebook CBOT, calendários de entrega): os links foram localizados, mas o site bloqueia este ambiente. **Toda especificação contratual do protocolo está marcada “a confirmar no Rulebook”** e será conferida com o arquivo oficial antes da execução.
2. Datas exatas de lançamento do UB (2010) e do TN (2016) e a cesta histórica de cada contrato: confirmar no Rulebook ou nos *Special Executive Reports* da CME.
3. *The All Weather Story* (Bridgewater): não li o documento inteiro.
4. Fama–Bliss (1987) e Modigliani–Sutch (1966): sem DOI; citação confirmada por fontes secundárias.
5. Licenciamento dos CFI/Ibbotson Bond Indices: desconhecido.
6. Referência primária sobre convexity bias: pendente.

## 10. Conhecimento prévio que pode contaminar o pré-registro

Declaro, antes de qualquer cálculo novo, o que já conheço dos resultados:
- (a) as estatísticas publicadas de CFI 1926–2025 citadas acima;
- (b) em linhas gerais, a evidência de Frazzini–Pedersen sobre Sharpe decrescente na maturidade em Treasuries;
- (c) a trajetória macro dos yields (alta até 1981, queda até 2020, choque de 2022).

As hipóteses foram formuladas a partir de teoria publicada antes desses dados. Ainda assim, **não são “cegas”**, e a validação histórica fora da amostra é, na melhor hipótese, **pseudo-out-of-sample**.
