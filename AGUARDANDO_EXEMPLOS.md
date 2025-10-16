# 📋 AGUARDANDO EXEMPLOS PARA IMPLEMENTAÇÃO CORRETA

## 🎯 **REGRAS ESTABELECIDAS**

### **✅ Regra de Apostas Individuais**
**Apostas individuais APENAS quando:**
1. **Mais de um mercado atingir pontuação** (ex: 2+ mercados aprovados)
2. **Um time for muito favorito sobre outro** (ex: diferença significativa de favoritismo)

### **❌ Problema Atual**
O bot está enviando apostas individuais quando deveria enviar apostas combinadas.

---

## 📊 **EXEMPLOS ATUAIS (INCORRETOS)**

### **❌ Palmeiras vs RB Bragantino (3 mercados aprovados)**
```
🎯 Palmeiras - Gols Total MAIS 1.5 (70/100) ← INDIVIDUAL (ERRADO)
🎯 RB Bragantino - Escanteios Total MAIS 8.5 (64.5/100) ← INDIVIDUAL (ERRADO)
🎯 RB Bragantino - Cartões Total MAIS 3.5 (56.5/100) ← INDIVIDUAL (ERRADO)
```
**Deveria ser**: Apostas combinadas

### **❌ Fortaleza EC vs Vasco DA Gama (3 mercados aprovados)**
```
🎯 Fortaleza EC - Escanteios Total MAIS 8.5 (63.5/100) ← INDIVIDUAL (ERRADO)
🎯 Fortaleza EC - Escanteios 2T MAIS 3.0 (60.5/100) ← INDIVIDUAL (ERRADO)
🎯 Fortaleza EC - Escanteios 1T MAIS 2.5 (54.5/100) ← INDIVIDUAL (ERRADO)
```
**Deveria ser**: Apostas combinadas

---

## ❓ **AGUARDANDO SEUS EXEMPLOS**

### **1. 📋 Exemplos de Apostas Individuais CORRETAS**
**Por favor, me envie exemplos de quando uma aposta individual deveria ser enviada:**
- Exemplo de time muito favorito
- Exemplo de situação específica
- Critérios para identificar favoritismo

### **2. 📋 Exemplos de Apostas Combinadas ESPERADAS**
**Por favor, me envie exemplos de como você quer que as apostas combinadas sejam formatadas:**
- Formato da mensagem
- Quantas apostas por combinação
- Critérios para combinar mercados

### **3. 📋 Exemplos de Situações que NÃO DEVEM SER ENVIADAS**
**Por favor, me envie exemplos de situações onde NÃO deveria enviar nada:**
- Critérios para não enviar
- Situações específicas

---

## 🎯 **IMPLEMENTAÇÃO PLANEJADA**

### **Após receber seus exemplos, implementarei:**

1. **Sistema de Detecção de Múltiplos Mercados**
   - Contar mercados aprovados por jogo
   - Se 2+ mercados → Apostas combinadas
   - Se 1 mercado → Verificar favoritismo

2. **Sistema de Detecção de Favoritismo**
   - Analisar diferença de força entre times
   - Critérios baseados nos seus exemplos
   - Se muito favorito → Aposta individual

3. **Sistema de Formatação**
   - Apostas individuais: Formato atual
   - Apostas combinadas: Formato baseado nos seus exemplos

4. **Sistema de Filtros**
   - Aplicar critérios para não enviar
   - Baseado nos seus exemplos

---

## 📝 **STATUS**

- ✅ **Regras identificadas**
- ✅ **Problema atual documentado**
- ⏳ **Aguardando exemplos do usuário**
- ⏳ **Implementação pendente**

---

**📊 Data: 14/10/2025 - 23:20**
**🎯 Status: Aguardando Exemplos para Implementação**
**📋 Próximo: Implementar Sistema Baseado nos Exemplos**

---

## 💬 **INSTRUÇÕES**

**Por favor, envie:**

1. **Exemplos de apostas individuais corretas** (quando deveria enviar individual)
2. **Exemplos de apostas combinadas esperadas** (formato desejado)
3. **Exemplos de situações que não devem ser enviadas** (critérios de filtro)

**Depois dos exemplos, implementarei o sistema completo! 🚀**

