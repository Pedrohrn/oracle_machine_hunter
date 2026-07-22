## Execução do Script

```bash
python3 nome_que_salvou_o_script.py
```

Isso só vai deixar o script ativo na sua sessão atual.

Para manter o script rodando sempre que você ligar/reiniciar o PC, crie um serviço e o inicie com o comando:

```bash
sudo systemctl start meu_servico.service # machine_hunter.service
```

## Atualizar os Serviços Daemon

```bash
sudo systemctl daemon-reload
```

## Atualizar o Serviço do Script

Ao atualizar o arquivo:

```bash
sudo systemctl restart meu_servico.service # machine_hunter.service
```
