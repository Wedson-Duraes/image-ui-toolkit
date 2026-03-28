# 🎨 Kit de Tratamento de Imagens - Wedss

Pipeline completo para manipulação de imagens voltado para **UI, sistemas desktop e jogos**.

---

## 🚀 Funcionalidades

Este projeto contém 3 ferramentas principais:

- 🔄 Conversão de imagens para PNG
- 🎯 Padronização para UI (com glow e hover)
- 🧩 Geração de ícones `.ICO` (Windows)

---

## 📁 Estrutura do Projeto

```

tratamento_imagem/
│
├── converter_png/
│   ├── converter_para_png.py
│   ├── input_imagens/
│   └── output_png/
│
├── padronizar_png/
│   ├── tratamento_imagens_ui.py
│   ├── input_imagens/
│   └── output_icons/
│
└── gerador_ico/
├── gerar_ico_lote.py
├── input_imagens/
└── output_ico/

````

---

## ⚙️ Requisitos

Instale a dependência:

```bash
python -m pip install pillow
````

---

# 🔄 1. Conversor para PNG

📍 Caminho:

```
converter_png/converter_para_png.py
```

### ✔ Objetivo

Converter qualquer formato de imagem para PNG em lote.

### 📥 Formatos suportados

* `.webp`
* `.jpg` / `.jpeg`
* `.bmp`
* `.tiff` / `.tif`
* `.gif`
* `.png`

### ▶️ Como usar

1. Coloque as imagens em:

```
converter_png/input_imagens/
```

2. Execute:

```bash
python converter_para_png.py
```

3. Escolha:

```
3 - Converter tudo da pasta input_imagens
```

### 📤 Saída

```
converter_png/output_png/
```

---

# 🎯 2. Padronização para UI

📍 Caminho:

```
padronizar_png/tratamento_imagens_ui.py
```

### ✔ Objetivo

Preparar imagens para uso em interfaces.

### 🔧 Recursos

* Remoção de fundo preto automática
* Centralização da imagem
* Padding automático
* Preserva proporção
* Gera versões:

| Tipo  | Descrição        |
| ----- | ---------------- |
| clean | imagem normal    |
| glow  | borda roxa       |
| hover | brilho aumentado |

### 📐 Tamanhos gerados

* 64x64
* 128x128
* 256x256

### ▶️ Como usar

1. Coloque as imagens em:

```
padronizar_png/input_imagens/
```

2. Execute:

```bash
python tratamento_imagens_ui.py
```

3. Escolha:

```
3 - Processar tudo da pasta input_imagens
```

### 📤 Saída

```
padronizar_png/output_icons/
```

---

# 🧩 3. Gerador de ICO

📍 Caminho:

```
gerador_ico/gerar_ico_lote.py
```

### ✔ Objetivo

Gerar arquivos `.ICO` compatíveis com Windows.

### 📥 Formatos suportados

* `.png`
* `.webp`
* `.jpg`
* `.jpeg`
* `.bmp`
* `.tiff`
* `.gif`

### 📐 Tamanhos incluídos no ICO

* 256x256
* 128x128
* 64x64
* 32x32
* 16x16

### ▶️ Como usar

1. Coloque as imagens em:

```
gerador_ico/input_imagens/
```

2. Execute:

```bash
python gerar_ico_lote.py
```

3. Escolha:

```
3 - Gerar ICO de tudo da pasta input_imagens
```

### 📤 Saída

```
gerador_ico/output_ico/
```

---

# 🔁 Pipeline Recomendado

```text
Imagem original
   ↓
[1] Converter para PNG
   ↓
[2] Padronizar (UI)
   ↓
[3] Gerar ICO
```

---

## 💡 Dicas

* Use imagens com fundo transparente sempre que possível
* Prefira imagens quadradas
* Evite imagens menores que 64px
* Glow funciona melhor em fundos escuros

---

## ❤️ Apoie o projeto

Se esse projeto te ajudou, considere apoiar:

👉 **[Doar via PayPal](https://www.paypal.com/donate/?hosted_button_id=C86YRMYHEGZRJ)**

---

## 📌 Uso

Uso livre para projetos pessoais e comerciais.

---

## 👨‍💻 Autor

Wedson Durães
Projeto focado em automação de imagens para UI, sistemas e jogos.

---
