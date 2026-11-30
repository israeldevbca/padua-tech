# Pádua Tech: segurança e LGPD do site

Versão 1.0 · 30/11/2026 · Responsável: Israel Pádua

> Este documento é técnico e não é parecer jurídico. Se o negócio crescer (CNPJ, funcionários, sistema com cadastro), vale uma revisão com advogado especializado.

## 1. Arquitetura e escopo

| Item | Situação |
|---|---|
| Tipo | Site estático (HTML + CSS), duas páginas: `index.html` e `privacidade.html` |
| Hospedagem | GitHub Pages (HTTPS fornecido pelo GitHub) |
| JavaScript | Nenhum. A CSP proíbe qualquer script |
| Backend, API, banco de dados | Nenhum |
| Formulários, login, sessões | Nenhum |
| Cookies, localStorage, analytics, pixels | Nenhum |
| Recursos de terceiros carregados pela página | Nenhum (fontes Inter e Space Grotesk hospedadas no próprio site, licença SIL OFL 1.1) |
| Contato | Links para `wa.me` (o usuário sai do site e vai para o WhatsApp) |

**Decisão de projeto (Privacy/Security by Design):** a forma mais segura de proteger dados é não coletá-los. O site não tem formulário. O contato acontece pelo WhatsApp, que o público já usa. Isso elimina por construção as classes de ataque que dependem de servidor ou de entrada de dados.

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
- **Referrer Policy:** `no-referrer`, para que o site não informe a origem a destinos externos.
- **Links externos** com `rel="noopener noreferrer"`.
- **Nenhum terceiro carregado:** o Google Fonts foi removido, porque enviava o IP do visitante ao Google.
- **Minimização:** só existem os arquivos necessários (a fonte Space Grotesk 500, que não era usada, foi removida).

### Limitações conhecidas (risco aceito)

| Limitação | Risco | Tratamento |
|---|---|---|
| O GitHub Pages não permite configurar cabeçalhos HTTP (`Strict-Transport-Security` próprio, `X-Frame-Options`, `frame-ancestors`, `Permissions-Policy`) | Baixo: clickjacking não tem efeito porque a página não tem ações sensíveis | Aceito. Se migrar para Cloudflare Pages ou Netlify, configurar os cabeçalhos |
| O GitHub registra o IP dos visitantes por segurança | Baixo, e está fora do controle do site | Informado na Política de Privacidade |

## 4. Inventário de dados pessoais e registro das operações (modelo simplificado, pequeno porte)

| # | Operação | Dados | Titulares | Finalidade | Base legal | Onde ficam | Compartilhamento | Retenção |
|---|---|---|---|---|---|---|---|---|
| 1 | Acesso ao site | IP, navegador (logs do servidor) | Visitantes | Segurança da hospedagem | Tratado pelo GitHub como controlador próprio | GitHub | Nenhum pela Pádua Tech | Definida pelo GitHub |
| 2 | Contato e orçamento | Nome, telefone, etapa/casa, descrição do problema, fotos | Clientes | Orçar e agendar | Art. 7º, V | WhatsApp no celular do Israel | Meta (WhatsApp) | 12 meses após o último atendimento |
| 3 | Pagamento | Nome e banco do comprovante Pix | Clientes | Confirmar o pagamento | Art. 7º, V e II (quando houver obrigação fiscal) | App do banco / WhatsApp | Instituição financeira | Prazo legal, quando houver; senão 12 meses |
| 4 | Atendimento no aparelho | Acesso eventual a arquivos do cliente | Clientes | Executar o serviço | Art. 7º, V | Aparelho do cliente; cópia temporária só se houver backup pedido | Nenhum | Cópia temporária apagada em até 7 dias após a entrega |

Nenhuma operação usa consentimento como base legal. Nenhuma trata dados sensíveis (art. 5º, II) de forma intencional. Atenção: os arquivos do cliente podem conter dados sensíveis, por isso vale o compromisso de não acessar o que não for necessário.

**Encarregado:** não nomeado. A Resolução CD/ANPD nº 2/2022 dispensa agentes de pequeno porte, desde que haja canal de comunicação (WhatsApp/e-mail), informado na Política de Privacidade.

## 5. Retenção e descarte

- **Conversas de clientes:** revisar a cada 3 meses e apagar as que passaram de 12 meses desde o último atendimento.
- **Cópias de backup de clientes:** apagar em até 7 dias após a entrega. Usar exclusão segura, ou formatar o disco criptografado.
- **Senhas de clientes:** nunca são guardadas.

## 6. Relatório de testes

Executados em 30/11/2026, num Chrome headless controlado por Playwright, contra servidor local, em telas de 1280 px e 390 px (celular).

| Teste | Resultado |
|---|---|
| Requisições a domínios externos ao carregar as páginas | **0** (index e privacidade, nas duas larguras) |
| Cookies criados | **0** |
| localStorage / sessionStorage | **0 / 0** |
| Erros ou avisos no console (incluindo violações de CSP) | **0** |
| Requisições com falha | **0** |
| Âncoras internas quebradas | **0** |
| Links internos (`index.html` ↔ `privacidade.html`) | HTTP 200 |
| Links externos com `noopener noreferrer` | Todos |
| Rolagem horizontal no celular | Não há |
| **Teste negativo de CSP:** injetar script inline e imagem externa após o carregamento | **Bloqueados** (script não executou; 2 violações registradas) |
| Validação de HTML (`html-validate` 11.24.0, regras recomendadas) | 0 erros |
| Varredura de segredos (chaves de API, tokens, chaves privadas, senhas) | Nenhum encontrado |
| Dependências | O site publicado não tem dependências. As fontes vieram de `@fontsource` 5.3.0 (`npm` reportou 0 vulnerabilidades) |

**Não executado (depende do site publicado):**

- [ ] Varredura OWASP ZAP (baseline) contra a URL pública
- [ ] Conferir HTTPS forçado e certificado (Settings › Pages › *Enforce HTTPS*)
- [ ] Conferir cabeçalhos em securityheaders.com ou no Mozilla Observatory (as limitações da seção 3 devem aparecer lá)
- [ ] Testar os botões do WhatsApp num celular real, com o número verdadeiro

## 7. Plano de resposta a incidentes

**Exemplos de incidente:** perda ou roubo do celular de atendimento; conta do WhatsApp ou do GitHub invadida; site alterado sem autorização; arquivo de cliente exposto.

1. **Conter (na hora):** bloquear e apagar o celular remotamente; trocar a senha e reativar o 2FA da conta afetada; se o site foi alterado, reverter o commit no GitHub.
2. **Avaliar (até 24 h):** quais dados e quais clientes foram afetados, e se há risco ou dano relevante a eles.
3. **Comunicar:** avisar os clientes afetados pelo WhatsApp ou pessoalmente. Se houver risco ou dano relevante, comunicar a ANPD no prazo e na forma da regulamentação vigente, conferindo o regulamento atual de comunicação de incidentes no site da ANPD.
4. **Registrar:** data, o que aconteceu, dados afetados, medidas tomadas. Guardar o registro.
5. **Corrigir:** aplicar a medida que evita a repetição e atualizar este documento.

## 8. Rotina de manutenção

- A cada alteração do site: repetir os testes da seção 6.
- A cada 3 meses: revisar retenção (seção 5) e conferir se a Política de Privacidade continua verdadeira.
- Manter 2FA ativo no GitHub e no WhatsApp; manter bloqueio de tela no celular e criptografia no disco de backups.
