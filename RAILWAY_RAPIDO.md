# ⚡ Railway - Guia Ultra Rápido (5 minutos)

## 🎯 Resumo em 8 Passos

### 1️⃣ **GitHub** (2 min)
```bash
git add .
git commit -m "Deploy para Railway"
git push
```

### 2️⃣ **Railway** (30 seg)
- Acesse: https://railway.app
- Login with GitHub
- Autorize o acesso

### 3️⃣ **Novo Projeto** (30 seg)
- Clique "New Project"
- "Deploy from GitHub repo"
- Selecione seu repositório VALBot-PRO

### 4️⃣ **Variáveis** (2 min)
Clique "Variables" e adicione:

```
FOOTBALL_API_KEY=c15aea7dad2591c08a64bc0c43b58df5
THE_ODDS_API_KEY=a7665f51a922b0799a61f3b0be19fe74
OPENWEATHER_API_KEY=418d4d59295474635f348f17478251dd
TELEGRAM_BOT_TOKEN=8489705648:AAFqI0E75PeHpTEi1NkinWoPm5HZvdwp4us
TELEGRAM_CHAT_ID=6024795070
WEATHER_API_KEY=5c5ad6a98463434690e32356250209
```

### 5️⃣ **Aguarde Deploy** (2-3 min)
- Railway faz deploy automaticamente
- Aguarde até aparecer ✅ "Success"

### 6️⃣ **Gerar URL** (30 seg)
- Settings → Generate Domain
- Copie a URL gerada

### 7️⃣ **Acessar Dashboard** (10 seg)
```
https://sua-url.up.railway.app/index_v9.html
```

### 8️⃣ **Verificar Logs** (1 min)
- Clique "Logs"
- Procure por: "✅ Módulos inicializados com sucesso"

---

## ✅ Checklist Rápido

- [ ] Código no GitHub
- [ ] Conta no Railway criada
- [ ] Projeto criado e vinculado ao repositório
- [ ] 6 variáveis de ambiente adicionadas
- [ ] Deploy com status "Success"
- [ ] URL pública gerada
- [ ] Dashboard acessível
- [ ] Logs sem erros

---

## 🆘 Problemas? Soluções Rápidas

| Problema | Solução Rápida |
|----------|----------------|
| Deploy falhou | Confira se tem todas as 6 variáveis |
| Dashboard não abre | Adicione `/index_v9.html` na URL |
| Erro nos logs | Verifique se as API keys estão corretas |
| Bot reiniciando | Veja os logs - geralmente é API key inválida |

---

## 💰 Custo

- ✅ **$5 grátis/mês** (renovável)
- ✅ Suficiente para rodar 24/7
- ✅ Não precisa cartão para começar

---

## 📱 Links Importantes

Salve estes links:

1. **Dashboard Railway**: https://railway.app/dashboard
2. **Dashboard Bot**: `https://sua-url.up.railway.app/index_v9.html`
3. **Guia Completo**: Veja `DEPLOY_RAILWAY_PASSO_A_PASSO.md`

---

## 🎉 Pronto!

Seu bot está rodando 24/7! 🚀

**Próximo passo**: Monitore os logs e o dashboard nas primeiras horas.

---

**⚠️ IMPORTANTE**: Para guia detalhado com screenshots e troubleshooting completo, veja:
- `DEPLOY_RAILWAY_PASSO_A_PASSO.md`
