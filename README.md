# CaixaSaúde — Sistema de Caixa Clínico Interativo

O CaixaSaúde é uma aplicação desktop desenvolvida em Python voltada para o gerenciamento de fluxo de caixa interno, controle de estoque físico de cédulas e moedas, e otimização de troco em clínicas médicas. O sistema conta com uma interface moderna em formato de painel (dashboard), persistência de dados local e um assistente inteligente para soluções de troco complexas.

---

## Funcionalidades Principais

* **Nova Venda (Faturamento Real):** Identificação de pacientes (Matriculados ou Particulares), categorização por tipo de atendimento (Consulta, Exame, Procedimento, Mensalidade, Outros) e cálculo de troco automatizado.
* **Painel de Soluções Inteligentes:** Caso o caixa não possua cédulas ou moedas exatas para o troco, o sistema calcula e sugere soluções alternativas em tempo real (por exemplo: pedir um valor menor em moedas ao paciente para devolver uma nota redonda).
* **Controle Estrito de Gaveta:** Monitoramento físico do estoque de dinheiro na gaveta por denominação (de moedas de R$ 0,05 a notas de R$ 100,00), deduzindo os valores automaticamente a cada transação realizada com sucesso.
* **Sincronização e Reset Diário:** O estado físico da gaveta é salvo no banco de dados e reiniciado ou restaurado de forma inteligente com base na data atual do sistema, evitando perda de dados entre reinicializações.
* **Histórico e Consultas:** Aba dedicada para monitorar o faturamento líquido do dia atual e uma ferramenta de busca retroativa para consultar vendas de datas específicas.

---

## Design e Experiência do Usuário (UX)

O visual foi projetado utilizando uma paleta de cores personalizada baseada no conceito Verde Saúde, proporcionando uma interface limpa, profissional e confortável para longas jornadas de trabalho.

* Componentes visuais customizados (Cards com bordas suaves, entradas modernas e botões interativos com efeito hover).
* Suporte a carregamento dinâmico de logotipo institucional (com fallback elegante para um símbolo padrão caso a biblioteca de imagem de terceiros não esteja instalada).

---

## Tecnologias Utilizadas

* **Python 3** (Linguagem base)
* **Tkinter / ttk** (Construção da interface gráfica do usuário)
* **SQLite3** (Banco de dados embutido e relacional para persistência de dados)
* **Pillow (PIL)** (Processamento e redimensionamento inteligente da logo do cliente)

---

## Como Executar o Projeto

1. **Clonar o repositório:**
   ```bash
   git clone [https://github.com/seu-usuario/caixa-saude.git](https://github.com/seu-usuario/caixa-saude.git)
   cd caixa-saude
