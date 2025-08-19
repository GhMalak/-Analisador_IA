# analisar_proposta.py

import os
import fitz
import openai
from dotenv import load_dotenv # Importa a função
from fpdf import FPDF
from datetime import datetime

# --- CONFIGURAÇÃO E CARREGAMENTO DAS CHAVES ---

# Caminho explícito para o seu arquivo .env
caminho_env = os.path.join(os.path.dirname(__file__), '.env')

# Carrega o arquivo .env do caminho especificado
# O argumento override=True força o script a usar os valores deste arquivo
# em vez de qualquer variável de sistema com o mesmo nome.
load_dotenv(dotenv_path=caminho_env, override=True) 

# Pega a chave do ambiente que acabamos de carregar
api_key_carregada = os.getenv("OPENAI_API_KEY")
# Carrega o nome do modelo do arquivo .env
NOME_MODELO_CUSTOMIZADO = os.getenv("NOME_MODELO_CUSTOMIZADO")

# --- DEBUG: Vamos imprimir a chave para ter certeza ---
if api_key_carregada:
    # Imprime apenas os primeiros e últimos caracteres para segurança
    print(f"Chave da API carregada com sucesso, começando com: '{api_key_carregada[:7]}...' e terminando com: '...{api_key_carregada[-4:]}'")
else:
    print("ERRO CRÍTICO: Não foi possível carregar a OPENAI_API_KEY do arquivo .env. Verifique o arquivo.")
    exit() # Encerra o script se a chave não for encontrada

# Configura a chave na biblioteca da OpenAI
openai.api_key = api_key_carregada

# --- FUNÇÃO PARA CHAMAR A IA ---
def chamar_ia_para_analise(texto_proposta: str) -> str:
    """Envia o texto da proposta para o modelo de IA e retorna a análise."""
    print("Enviando proposta para análise da IA...")
    
    # Usamos o prompt detalhado que já definimos
    prompt_completo = f"""Você é um Analista-GPT, especialista em conformidade de projetos do GDF. Sua tarefa é analisar o Plano de Trabalho abaixo e gerar APENAS o conteúdo técnico das correções necessárias para um ofício, em formato de tópicos.

[PLANO DE TRABALHO]
{texto_proposta}
"""
    try:
        response = openai.chat.completions.create(
            model=NOME_MODELO_CUSTOMIZADO,
            messages=[
                {"role": "system", "content": "Gere apenas o conteúdo técnico para o corpo de um ofício de correção."},
                {"role": "user", "content": prompt_completo}
            ],
            temperature=0.4
        )
        print("Análise recebida da IA.")
        return response.choices[0].message.content
    except Exception as e:
        print(f"ERRO: Falha na comunicação com a API da OpenAI: {e}")
        return "ERRO AO GERAR ANÁLISE."

# --- FUNÇÃO PARA GERAR O PDF ---
class PDF(FPDF):
    def header(self):
        self.set_font('Arial', 'B', 12)
        self.cell(0, 10, 'GOVERNO DO DISTRITO FEDERAL', 0, 1, 'C')
        self.cell(0, 10, 'SECRETARIA DE ESTADO DE TURISMO DO DISTRITO FEDERAL', 0, 1, 'C')
        self.ln(10)

    def footer(self):
        self.set_y(-15)
        self.set_font('Arial', 'I', 8)
        self.cell(0, 10, f'Página {self.page_no()}', 0, 0, 'C')

def gerar_pdf_oficio(texto_analise: str, nome_arquivo_saida: str):
    """Cria o arquivo PDF do ofício usando o template e a análise da IA."""
    print(f"Gerando PDF: {nome_arquivo_saida}...")
    
    # Carrega o template
    with open('templates/template_oficio.txt', 'r', encoding='utf-8') as f:
        template = f.read()

    # Substitui os marcadores
    template = template.replace('{{CONTEUDO_IA}}', texto_analise)
    template = template.replace('[DATA_ATUAL]', datetime.now().strftime('%d de %B de %Y'))
    template = template.replace('[NOME_SERVIDOR]', os.getenv("NOME_SERVIDOR", "Nome não configurado"))
    template = template.replace('[CARGO_SERVIDOR]', os.getenv("CARGO_SERVIDOR", "Cargo não configurado"))
    # Outros placeholders como [NOME_EMPRESA] podem ser preenchidos manualmente ou extraídos pela IA

    # Cria o PDF
    pdf = PDF()
    pdf.add_page()
    pdf.set_font('Arial', '', 12)
    
    # A biblioteca fpdf2 precisa que o texto seja decodificado corretamente
    for linha in template.split('\n'):
        pdf.multi_cell(0, 7, linha.encode('latin-1', 'replace').decode('latin-1'))

    pdf.output(nome_arquivo_saida)
    print("PDF gerado com sucesso!")

# --- FLUXO PRINCIPAL DE EXECUÇÃO ---
if __name__ == "__main__":
    # 1. Encontrar o PDF na pasta de entrada
    pasta_input = 'input_propostas/'
    arquivos_input = [f for f in os.listdir(pasta_input) if f.endswith('.pdf')]
    
    if not arquivos_input:
        print("Nenhum PDF encontrado na pasta 'input_propostas'. Adicione um arquivo para analisar.")
    else:
        nome_arquivo_proposta = arquivos_input[0]
        caminho_completo = os.path.join(pasta_input, nome_arquivo_proposta)
        print(f"Analisando o arquivo: {nome_arquivo_proposta}")

        # 2. Extrair o texto do PDF
        with fitz.open(caminho_completo) as doc:
            texto_proposta = "".join(page.get_text() for page in doc)

        # 3. Chamar a IA para análise
        analise_da_ia = chamar_ia_para_analise(texto_proposta)

        if "ERRO" not in analise_da_ia:
            # 4. Gerar o PDF de saída
            nome_base = os.path.splitext(nome_arquivo_proposta)[0]
            nome_arquivo_saida = f"output_oficios/OFICIO_RESPOSTA_{nome_base}.pdf"
            gerar_pdf_oficio(analise_da_ia, nome_arquivo_saida)
            
            # 5. Opcional: Mover o arquivo analisado para uma pasta de "processados"
            # os.rename(caminho_completo, f"input_propostas/processados/{nome_arquivo_proposta}")

