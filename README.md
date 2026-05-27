# 🍽️ Chef & Receitas

Sistema desktop profissional de gerenciamento de receitas culinárias.
Desenvolvido em Python com interface moderna CustomTkinter e banco de dados SQLite.

---

## 📦 Estrutura do Projeto

```
receitas_app/
│
├── main.py                        # Ponto de entrada
├── build.py                       # Script para gerar .exe
├── requirements.txt
├── receitas.db                    # Banco SQLite (gerado automaticamente)
│
├── banco/
│   ├── conexao.py                 # Conexão e criação das tabelas
│   ├── receitas.py                # DAO de receitas (CRUD + busca)
│   └── categorias.py              # DAO de categorias (CRUD)
│
├── interface/
│   ├── janela_principal.py        # Janela raiz + gerenciador de telas
│   ├── estilos/
│   │   └── tema.py                # Paleta, fontes, ícones
│   ├── componentes/
│   │   └── sidebar.py             # Menu lateral
│   └── telas/
│       ├── dashboard.py           # Tela inicial com estatísticas
│       ├── lista_receitas.py      # Grid de receitas com busca
│       ├── form_receita.py        # Formulário criar/editar
│       ├── detalhe_receita.py     # Visualização completa
│       ├── categorias.py          # Gerenciamento de categorias
│       ├── backup.py              # Backup e restauração
│       └── exportar.py            # Exportação PDF + impressão
│
├── assets/
│   ├── imagens/
│   ├── icones/
│   └── logo/
│
├── backups/                       # Backups automáticos/manuais
├── pdfs/                          # PDFs exportados
└── exports/
```

---

## 🚀 Instalação e Execução

### 1. Pré-requisitos

- Python 3.10+
- pip

### 2. Instalar dependências

```bash
pip install -r requirements.txt
```

### 3. Executar

```bash
python main.py
```

O banco de dados `receitas.db` e as categorias padrão são criados automaticamente
na primeira execução.

---

## 📋 Funcionalidades

### Receitas
- ✅ Cadastrar, editar, excluir, duplicar
- ✅ Campos: nome, categoria, ingredientes, modo de preparo, tempo, rendimento, observações, foto, favorita
- ✅ Busca por nome e ingrediente
- ✅ Filtro por categoria
- ✅ Filtro de favoritas
- ✅ Exportar para PDF
- ✅ Visualização detalhada

### Categorias
- ✅ Criar, editar, excluir
- ✅ Cores personalizáveis
- ✅ 8 categorias padrão incluídas

### Backup
- ✅ Backup manual (pasta padrão ou destino escolhido)
- ✅ Backup automático programado (5 a 60 min)
- ✅ Restaurar a partir de qualquer arquivo .db
- ✅ Lista de backups com data e tamanho

### Interface
- ✅ Tema escuro moderno
- ✅ Menu lateral com ícones
- ✅ Dashboard com estatísticas
- ✅ Grade de cards responsiva
- ✅ Busca em tempo real

---

## 📄 Gerar Executável (.exe) para Windows

```bash
python build.py
```

O executável será gerado em `dist/ChefReceitas.exe`.

Para build manual:

```bash
pyinstaller --onefile --windowed --name "ChefReceitas" \
    --add-data "receitas.db;." \
    --add-data "assets;assets" \
    --hidden-import=customtkinter \
    --hidden-import=PIL._tkinter_finder \
    --hidden-import=reportlab \
    main.py
```

---

## 🔧 Tecnologias

| Biblioteca       | Uso                        |
|------------------|----------------------------|
| `customtkinter`  | Interface gráfica moderna  |
| `sqlite3`        | Banco de dados embutido    |
| `Pillow`         | Manipulação de imagens     |
| `reportlab`      | Geração de PDFs            |
| `pyinstaller`    | Empacotamento .exe         |

---

## 📝 Licença

Projeto pessoal de estudo e uso livre.
Desenvolvido com Python 3 + CustomTkinter.
