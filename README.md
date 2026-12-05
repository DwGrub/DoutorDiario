# Doutor Diário

Jogo diário de diagnóstico clínico. Site estático (index.html + cases.json + hypotheses.json).
Um caso por dia, trocando à 00:00 (Brasília). Todo domingo, um GitHub Actions acrescenta 7 casos novos ao fim de cases.json.

## Como publicar (grátis)
1. Crie um repositório público no GitHub e envie todos os arquivos desta pasta (inclusive a pasta .github).
2. No repositório: Settings > Secrets and variables > Actions > New secret, nome ANTHROPIC_API_KEY, valor = sua chave de API da Anthropic. Sem ela o site funciona, mas a geração semanal falha.
3. Na Cloudflare: Workers & Pages > Create > Pages > Connect to Git, escolha o repositório. Sem comando de build, com a raiz do repositório como diretório de saída.
4. Teste a automação: Actions > Casos da semana > Run workflow. Deve entrar um commit "Adiciona 7 casos da semana" e o site atualiza sozinho.

## Como funciona
- cases.json: {"start": "2026-12-06", "cases": [...]}. O caso do dia é o de índice (dia atual - start). Se os casos acabarem, o ciclo recomeça.
- Os novos casos entram sempre no fim, então os dias já agendados não mudam.
- O script evita diagnósticos já usados e só aceita diagnósticos da lista em hypotheses.json.
- Sinônimos ficam em hypotheses.json > synonyms. Para novos diagnósticos, acrescente em "list" (em ordem alfabética).
- Se o GitHub desativar o agendamento por inatividade, reative em Actions.
