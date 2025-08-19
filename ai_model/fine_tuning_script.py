import openai
import os
from dotenv import load_dotenv

def iniciar_treinamento():
    """
    Faz o upload dos dados de treinamento e inicia o job de fine-tuning na OpenAI.
    """
    load_dotenv(dotenv_path='ia_module/.env')
    openai.api_key = os.getenv("OPENAI_API_KEY")

    if not openai.api_key:
        raise ValueError("Chave da API da OpenAI não encontrada. Verifique seu arquivo .env.")

    caminho_dados = 'ia_module/2_training/dados_para_fine_tuning.jsonl'
    
    # 1. Upload do arquivo
    print("Fazendo upload do arquivo de treinamento...")
    with open(caminho_dados, "rb") as f:
        file_response = openai.files.create(file=f, purpose='fine-tune')
    file_id = file_response.id
    print(f"Upload concluído. ID do arquivo: {file_id}")

    # 2. Iniciar o job de fine-tuning
    print("Iniciando o job de fine-tuning...")
    job_response = openai.fine_tuning.jobs.create(
        training_file=file_id,
        model="gpt-3.5-turbo"
    )
    job_id = job_response.id
    print(f"Job iniciado com sucesso. ID do Job: {job_id}")
    print("\nO treinamento está em andamento. A OpenAI enviará um e-mail quando estiver concluído.")
    print("Para verificar o status, use o comando: openai.fine_tuning.jobs.retrieve('SEU_JOB_ID')")

if __name__ == '__main__':
    iniciar_treinamento()
