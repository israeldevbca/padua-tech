# Pádua Tech: segurança e LGPD do site

Versão 1.1 · 30/11/2026 · Responsável: Israel Pádua

> Este documento é técnico e não é parecer jurídico. Se o negócio crescer (CNPJ, funcionários, sistema com cadastro), vale uma revisão com advogado especializado.

**Site no ar:** https://israeldevbca.github.io/padua-tech/ · **Repositório:** https://github.com/israeldevbca/padua-tech

## 1. Arquitetura e escopo

| Item | Situação |
|---|---|
| Tipo | Site estático (HTML + CSS), duas páginas: `index.html` e `privacidade.html` |
| Hospedagem | GitHub Pages, conta `israeldevbca`, branch `main`, pasta raiz (HTTPS fornecido pelo GitHub) |
| JavaScript | Nenhum. A CSP proíbe qualquer script |
| Backend, API, banco de dados | Nenhum |
| Formulários, login, sessões | Nenhum |
| Cookies, localStorage, analytics, pixels | Nenhum |
| Recursos de terceiros carregados pela página | Nenhum (fontes Inter e Space Grotesk hospedadas no próprio site, licença SIL OFL 1.1) |
| Contato | Links para `wa.me/5561993141508` (o usuário sai do site e vai para o WhatsApp) |

**Decisão de projeto (Privacy/Security by Design):** a forma mais segura de proteger dados é não coletá-los. O site não tem formulário. O contato acontece pelo WhatsApp, que o público já usa. Isso elimina por construção as classes de ataque que dependem de servidor ou de entrada de dados.

**Observação:** a pasta `testes/` também é publicada pelo GitHub Pages (por exemplo, `/testes/zap-relatorio.html`). Ela contém só scripts e resultados de teste, sem dados pessoais além dos que já estão no site.

## 2. Requisitos do checklist que não se aplicam (e por quê)

| Requisito | Por que não se aplica |
|---|---|
| SQL Injection, banco de dados, consultas parametrizadas, backups de banco | Não existe banco de dados |
| Hash de senha (Argon2id), autenticação, MFA, sessões, cookies `Secure/HttpOnly/SameSite`, brute force, credential stuffing | Não existe login |
| CSRF, IDOR, Broken Access Control, autorização por permissões | Não existe área restrita nem operação que mude estado |
| RCE, Path Traversal, rate limiting, abuso de API | Não existe código de servidor nem API própria. O servidor é do GitHub |
| Banner de cookies e registro de consentimento | O site não usa cookies nem rastreadores. Um banner seria enganoso |
| Variáveis de ambiente para segredos | O projeto não tem segredos |

**Se no futuro for adicionado** formulário, agendamento online, login ou analytics, esta análise deixa de valer e todos esses itens voltam a ser obrigatórios antes da publicação.

## 3. Controles implementados

- **Content Security Policy** (via `<meta>`): `default-src 'none'; style-src 'self'; font-src 'self'; img-src 'self'; base-uri 'none'; form-action 'none'; upgrade-insecure-requests`. Sem `unsafe-inline`: todos os estilos ficam em `assets/css/site.css`.
- **Referrer Policy:** `no-referrer` (via `<meta>`), para que o site não informe a origem a destinos externos.
- **Links externos** com `rel="noopener noreferrer"`.
- **Nenhum terceiro carregado:** o Google Fonts foi removido, porque enviava o IP do visitante ao Google.
- **Minimização:** só existem os arquivos necessários (a fonte Space Grotesk 500, que não era usada, foi removida; as caixas de foto vazias foram retiradas porque não há fotos).
- **HTTPS forçado:** `https_enforced: true` no GitHub Pages; `http://` responde `301` para `https://`. O GitHub envia `Strict-Transport-Security: max-age=31556952`.
- **Commits sem e-mail pessoal:** o autor dos commits usa o endereço `noreply` do GitHub.

### Limitações conhecidas (risco aceito)

Cabeçalhos HTTP observados em produção em 30/11/2026 (`curl -I`, curl 8.13.0):

| Cabeçalho | Valor |
|---|---|
| `Strict-Transport-Security` | `max-age=31556952` (definido pelo GitHub, sem `includeSubDomains`/`preload`) |
| `Access-Control-Allow-Origin` | `*` (definido pelo GitHub) |
| `Content-Security-Policy` (cabeçalho) | ausente (a CSP vale pelo `<meta>`) |
| `X-Frame-Options`, `Permissions-Policy`, `X-Content-Type-Options`, `Referrer-Policy` (cabeçalho), `Cross-Origin-Opener-Policy` | ausentes |
| `Set-Cookie` | ausente |

| Limitação | Risco | Tratamento |
|---|---|---|
| O GitHub Pages não permite configurar cabeçalhos HTTP (CSP por cabeçalho, `frame-ancestors`, `X-Frame-Options`, `Permissions-Policy`, `X-Content-Type-Options`, HSTS próprio) | Baixo: clickjacking não tem efeito porque a página não tem ações sensíveis; os tipos de conteúdo servidos estão corretos | Aceito. Se migrar para Cloudflare Pages ou Netlify, configurar os cabeçalhos |
| `frame-ancestors` não funciona em CSP via `<meta>` (o navegador ignora e registra aviso) | Mesmo acima | Não adicionado de propósito; depende de cabeçalho |
| `Access-Control-Allow-Origin: *` definido pelo GitHub | Baixo: o conteúdo é público e não há credenciais nem dados privados | Aceito |
| O GitHub registra o IP dos visitantes por segurança | Baixo, e está fora do controle do site | Informado na Política de Privacidade |

## 4. Inventário de dados pessoais e registro das operações (modelo simplificado, pequeno porte)

**Dados do serviço (30/11/2026):** serviços oferecidos: computador (limpeza, otimização, formatação, remoção de vírus) e backup. Não atende Wi-Fi/roteador, impressora, celular nem Smart TV. Preços fixos (desde 30/11/2026; antes eram "a partir de"): visita e diagnóstico R$ 50; limpeza R$ 50; limpeza e otimização R$ 70; formatação R$ 100; formatação com backup R$ 150. **Formas de pagamento:** Pix, cartão de débito e cartão de crédito. **Área de atendimento:** somente o Condomínio Entre Lagos (Itapoã – DF). **CNPJ:** não possui. **Canal de privacidade:** WhatsApp (61) 99314-1508 e e-mail israeldepadua34@gmail.com. **Instagram:** @siqueira.israel.

| # | Operação | Dados | Titulares | Finalidade | Base legal | Onde ficam | Compartilhamento | Retenção |
|---|---|---|---|---|---|---|---|---|
| 1 | Acesso ao site | IP, navegador (logs do servidor) | Visitantes | Segurança da hospedagem | Tratado pelo GitHub como controlador próprio | GitHub | Nenhum pela Pádua Tech | Definida pelo GitHub |
| 2 | Contato e orçamento | Nome, telefone, etapa/casa, descrição do problema, fotos | Clientes | Orçar e agendar | Art. 7º, V | WhatsApp no celular do Israel | Meta (WhatsApp) | 12 meses após o último atendimento |
| 3 | Pagamento | Pix: nome e banco do comprovante. Cartão: dados do comprovante da maquininha (bandeira, últimos dígitos) | Clientes | Confirmar o pagamento | Art. 7º, V e II (quando houver obrigação fiscal) | App do banco / maquininha / WhatsApp | Instituição financeira do Pix; empresa da maquininha de cartão | Prazo legal, quando houver; senão 12 meses |
| 4 | Atendimento no aparelho | Acesso eventual a arquivos do cliente | Clientes | Executar o serviço | Art. 7º, V | Aparelho do cliente; cópia temporária em disco do Israel só se houver backup pedido | Nenhum | Cópia temporária apagada em até 7 dias após a entrega |

Nenhuma operação usa consentimento como base legal. Nenhuma trata dados sensíveis (art. 5º, II) de forma intencional. Atenção: os arquivos do cliente podem conter dados sensíveis, por isso vale o compromisso de não acessar o que não for necessário.

**Encarregado:** não nomeado. A Resolução CD/ANPD nº 2/2022 dispensa agentes de pequeno porte, desde que haja canal de comunicação (WhatsApp/e-mail), informado na Política de Privacidade.

### Conferência das promessas da Política de Privacidade (30/11/2026)

| Promessa | Situação confirmada pelo responsável | Efeito no texto publicado |
|---|---|---|
| (a) Bloqueio de tela no celular de atendimento | Sim | Mantida |
| (b) Verificação em duas etapas no WhatsApp | Sim | Mantida |
| (c) Backups de clientes em disco criptografado | **Não.** BitLocker verificado desligado nos discos C:, D:, E: e F: (propriedade `System.Volume.BitLockerProtection = 2`). O responsável decidiu não ativar | **Promessa removida** das seções 4 e 7 da política. O texto agora diz apenas que a cópia fica num disco do Israel e é apagada em até 7 dias |
| (d) Apagar cópias de backup em até 7 dias | Sim | Mantida |
| (e) Apagar conversas após 12 meses | Sim | Mantida |

Se o BitLocker (ou outra criptografia de disco) for ativado no futuro, a política pode voltar a mencionar disco criptografado, desde que isso seja conferido antes.

## 5. Retenção e descarte

- **Conversas de clientes:** revisar a cada 3 meses e apagar as que passaram de 12 meses desde o último atendimento.
- **Cópias de backup de clientes:** apagar em até 7 dias após a entrega. Como o disco não é criptografado, depois de apagar e esvaziar a lixeira, sobrescrever o espaço livre (no Windows: `cipher /w:D:\`, trocando `D:` pelo disco usado).
- **Senhas de clientes:** nunca são guardadas.

## 6. Relatório de testes

### 6.1 Testes locais (antes de publicar)

Executados em 30/11/2026 no Windows 10 Pro, com `testes/test_site.py` (Python 3.13.17, Playwright 1.65.2, Google Chrome 157.0.8103.81, headless) contra servidor local `http://127.0.0.1:8768/`, nas larguras 1280 px e 390 px. Saída completa: `testes/resultado-local.json`.

| Teste | Resultado |
|---|---|
| Requisições a domínios externos ao carregar as páginas | **0** (index e privacidade, nas duas larguras) |
| Cookies criados | **0** |
| localStorage / sessionStorage | **0 / 0** |
| Mensagens no console (qualquer tipo) | **0** |
| Requisições com falha / respostas ≥ 400 | **0 / 0** |
| Âncoras internas quebradas | **0** |
| Links internos (`index.html` ↔ `privacidade.html`) | HTTP 200 |
| Links externos com `noopener noreferrer` | Todos |
| Links do WhatsApp | Todos para `https://wa.me/5561993141508` |
| Placeholders (`[` ou `5561900000000`) no texto renderizado | **0** |
| Rolagem horizontal | Não há (1280 e 390 px) |
| **Teste negativo de CSP:** injetar script inline e imagem externa após o carregamento | **Bloqueados**: script não executou; imagem falhou com motivo `csp` sem sair do navegador; 2 violações registradas no console |
| Validação de HTML (`html-validate` 11.24.0, `html-validate:recommended`, via `npx`, Node 24.21.0) | **0 erros** |
| Varredura de segredos (regex para tokens GitHub `gh*_`/`github_pat_`, `sk-`, AWS `AKIA`/`ASIA`, Google `AIza`, Slack `xox*`, chaves privadas PEM, atribuições de senha/token/api key) nos 15 arquivos versionados | **0 ocorrências**. Controle positivo: 5 de 5 amostras falsas detectadas |
| Busca de placeholders em `.html` e `.md` (`Select-String -Pattern '\[','5561900000000'`) | **0** nos `.html`; nos `.md`, só caixas de checklist |
| Capturas de tela (desktop e celular, duas páginas) | Geradas e enviadas ao responsável; não versionadas |
| Fotos | Não se aplica (sem fotos; sem EXIF a remover) |

Correção feita durante os testes: o critério do teste negativo de CSP contava como "requisição externa" a tentativa que o Chrome registra mesmo quando a CSP a bloqueia. O script passou a separar tentativas bloqueadas (`requestfailed` com motivo `csp`) de requisições realmente feitas. Defeito do script, não do site.

### 6.2 Testes em produção

Executados em 30/11/2026 contra `https://israeldevbca.github.io/padua-tech/`.

| Teste | Ferramenta | Resultado |
|---|---|---|
| `curl -I https://…/padua-tech/` | curl 8.13.0 | `HTTP/1.1 200 OK` (também 200 em `privacidade.html`) |
| `curl -I http://…/padua-tech/` | curl 8.13.0 | `301 Moved Permanently` → `Location: https://israeldevbca.github.io/padua-tech/` |
| `testes/test_site.py <URL>` (mesmos critérios de 6.1; `israeldevbca.github.io` conta como próprio) | Playwright 1.65.2 + Chrome 157 | **APROVADO**: 0 externas, 0 cookies, 0 storage, 0 console, 0 falhas, 0 âncoras quebradas, sem rolagem horizontal, CSP bloqueou script e imagem. Saída: `testes/resultado-producao.json` |
| Cabeçalhos HTTP | curl 8.13.0 | Ver tabela da seção 3 |
| HTTPS forçado | GitHub API | `https_enforced: true` (ativado junto com o Pages). O `PUT … https_enforced=true` foi recusado 3 vezes com "The certificate does not exist yet"; esse campo de certificado se refere a domínio próprio, e o `*.github.io` já usa o certificado do GitHub. Redirecionamento 301 confirmado |
| Build do GitHub Pages | GitHub API | `status: built` |
| OWASP ZAP baseline (passivo: spider de 1 min + regras passivas, sem varredura ativa) | ZAP 2.17.1 (Automation Framework, Java Temurin 21.0.13.1) | **0 alertas altos/críticos**. Relatórios: `testes/zap-relatorio.html` e `testes/zap-relatorio.json` |

**Alertas do ZAP e tratamento:**

| Alerta (risco) | Onde | Classificação | Tratamento |
|---|---|---|---|
| CSP: Failure to Define Directive with No Fallback (Médio) | 3 páginas | Limitação do GitHub Pages: falta `frame-ancestors`, que só funciona por cabeçalho | Risco aceito (seção 3) |
| Cross-Domain Misconfiguration: `Access-Control-Allow-Origin: *` (Médio) | 4 URLs | Limitação do GitHub Pages | Risco aceito: conteúdo público, sem credenciais |
| Missing Anti-clickjacking Header (Médio) | 2 páginas | Limitação do GitHub Pages | Risco aceito: não há ações sensíveis na página |
| X-Content-Type-Options Header Missing (Baixo) | 5 URLs | Limitação do GitHub Pages | Risco aceito: tipos de conteúdo corretos |
| Re-examine Cache-control Directives (Informativo) | 3 páginas | `max-age=600` do GitHub; conteúdo público | Sem ação |
| Retrieved from Cache (Informativo) | 6 URLs | CDN do GitHub | Sem ação |

Nenhum alerta é corrigível dentro do site sem violar as regras do projeto (por exemplo, adicionar `frame-ancestors` ao `<meta>` não protege e gera aviso no console).

### 6.3 Pendências

- [x] Varredura OWASP ZAP (baseline) contra a URL pública
- [x] Conferir HTTPS forçado e redirecionamento (via API e `curl`)
- [x] Conferir cabeçalhos HTTP (via `curl -I`; securityheaders.com e Mozilla Observatory não foram usados)
- [ ] Testar os botões do WhatsApp num celular real. **Pendente:** precisa ser feito pelo responsável no celular dele
- [ ] Confirmar que a conta GitHub `israeldevbca` tem verificação em duas etapas. **Pendente:** não verificado pela automação

## 7. Plano de resposta a incidentes

**Exemplos de incidente:** perda ou roubo do celular de atendimento; conta do WhatsApp ou do GitHub invadida; site alterado sem autorização; arquivo de cliente exposto.

1. **Conter (na hora):** bloquear e apagar o celular remotamente; trocar a senha e reativar o 2FA da conta afetada; se o site foi alterado, reverter o commit no GitHub.
2. **Avaliar (até 24 h):** quais dados e quais clientes foram afetados, e se há risco ou dano relevante a eles.
3. **Comunicar:** avisar os clientes afetados pelo WhatsApp ou pessoalmente. Se houver risco ou dano relevante, comunicar a ANPD no prazo e na forma da regulamentação vigente, conferindo o regulamento atual de comunicação de incidentes no site da ANPD.
4. **Registrar:** data, o que aconteceu, dados afetados, medidas tomadas. Guardar o registro.
5. **Corrigir:** aplicar a medida que evita a repetição e atualizar este documento.

Atenção: como o disco de backups não é criptografado, perda ou roubo do computador com cópias de clientes dentro do prazo de 7 dias é um incidente que exige avaliação.

## 8. Rotina de manutenção

- A cada alteração do site: rodar `python testes/test_site.py` (local) e `npx html-validate index.html privacidade.html`; depois do push, rodar `python testes/test_site.py https://israeldevbca.github.io/padua-tech/`.
- A cada 3 meses: revisar retenção (seção 5) e conferir se a Política de Privacidade continua verdadeira.
- Manter 2FA ativo no GitHub e no WhatsApp e bloqueio de tela no celular. Criptografia de disco para backups: não usada por decisão do responsável (seção 4); se passar a ser usada, atualizar a política.
