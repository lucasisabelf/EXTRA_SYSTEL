import os
import time
import os.path
import psycopg2
from datetime import datetime

def obter_data_hora_criacao(arquivo):
    try:
        # Obtém informações do arquivo
        info = os.stat(arquivo)

        # Obtém a data e hora de criação
        data_hora_criacao = datetime.fromtimestamp(info.st_mtime).isoformat()

        return data_hora_criacao
    except:
        return True


def caracter_remove(txt):
    texto = txt.replace("\n", "").replace("    ", "").replace(", ", ",").replace(" (", "(")
    return texto

def analyze_file(arq, key_slice, value_slice):
    result = {}
    with open(arq, 'r') as f:
        for line in f:
            result[line[key_slice]] = caracter_remove(line[value_slice])
    return result

def conserva_analyze(arq):
    conserva_txt = open(arq, 'r')
    dict_conserva = {}
    for line in conserva_txt:
        dict_conserva[line[0:4]] = caracter_remove(line[104:194]) if line[0:4] != '0003' else caracter_remove(line[4:40])
    conserva_txt.close()
    return dict_conserva

def fraciona_analyze(arq):
    return analyze_file(arq, slice(0, 4), slice(104, None))

def alergia_analyze(arq):
    return analyze_file(arq, slice(0, 4), slice(104, None))

def forn_analyze(arq):
    return analyze_file(arq, slice(0, 4), slice(104, 217))

def info_analyze(arq):
    return analyze_file(arq, slice(0, 6), slice(106, None))

def conectar_banco(ip):
    try:
        if ip == 'localhost':
            conn = psycopg2.connect(
                dbname="cuora",
                user="postgres",
                password="postgres",
                host="localhost",
                port="5432"
            )
            return conn
        else:
            conn = psycopg2.connect(
            dbname="cuora",
            user="user",
            password="1234",
            host=ip,
            port="5432"    
            )
            return conn    
    except psycopg2.Error as e:
        print("Erro ao conectar ao banco de dados:", e)
        return None

def infoSystel_writer(arq, d_info, d_forn, d_aler, d_fra, d_con, ip):
    db = conectar_banco(ip)
    with open(arq, 'r') as item:
        for line in item:
            lote = line[90:102]
            cod_plu = line[3:9]
            cod_info = line[68:74]
            cod_aler = line[126:130]
            cod_forn = line[86:90]
            cod_frac = line[122:126]
            cod_cons = line[134:138]

            info = d_info[cod_info] if cod_info in d_info else " "
            aler = d_aler[cod_aler] if cod_aler in d_aler else " "
            forn = d_forn[cod_forn] if cod_forn in d_forn else " "
            cons = d_con[cod_cons] if cod_cons in d_con else " "
            frac = d_fra[cod_frac] if cod_frac in d_fra else " "

            if len(forn) < 158 and forn != " ":
                forn = forn + ' ' * (158 - len(forn))

            forn_frac = forn + ' ' + frac
            lote = int(lote)

            if lote > 0:
                enviar_inf(str(lote), cod_plu, db, 'lot')
            if info != " ":
                enviar_inf(d_info[cod_info], cod_plu, db, 'extra_field1')
            if aler != " ":
                enviar_inf(d_aler[cod_aler], cod_plu, db, 'extra_field2')
            if cons != " ":
                enviar_inf(d_con[cod_cons], cod_plu, db, 'preservation_info')
            if forn != " " or frac != " ":
                enviar_inf(forn_frac, cod_plu, db, 'ingredients')

    db.close()
    print(ip)


def itens_analize(arq):
    arquivoItensMgv = open(arq, 'r')
    arquivoMGV7 = open('../itens.TXT', 'w')
    for l in arquivoItensMgv:
        if len(l) < 60:
            textoModificado = l.replace("\n", " ")

        else: 
            textoModificado = l

        arquivoMGV7.write(textoModificado)

    arquivoItensMgv.close()
    arquivoMGV7.close()


#DB

_ALLOWED_COLUMNS = {'lot', 'extra_field1', 'extra_field2', 'preservation_info', 'ingredients', 'tare'}

def enviar_inf(t, p, db, campo):
    if campo not in _ALLOWED_COLUMNS:
        print(f"Coluna não permitida: {campo}")
        return
    cur = db.cursor()
    cur.execute(f"UPDATE product SET {campo} = %s WHERE product_id = %s", (t, p))
    db.commit()


def file_ports_ex():
    try:
        if not os.path.isfile('porta.txt'):
            open('porta.txt', 'w').close()
        return open('porta.txt', 'r')
    except OSError as e:
        print('erro ao ler arquivo de portas:', e)





_SETOR_NOMES = {
    '01': 'GERAL', '02': 'HORTIFRUTI', '03': 'PADARIA', '04': 'AÇOGUE',
    '05': 'FRIOS', '06': 'PREPARAÇÃO', '07': 'NOBRE', '08': 'HORTIFRUTI',
    '09': 'GERAL 09', '10': 'GERAL 10', '11': 'GERAL 11', '12': 'GERAL 12',
}

def setorWrite(array_setor):
    arquivo = '../setor.txt'
    if not (os.path.isfile(arquivo)):
        with open(arquivo, 'w') as setor_file:
            for i in range(1, 13):
                setor = str(i).zfill(2)
                nome = _SETOR_NOMES.get(setor, f'GERAL {setor}')
                setor_file.write(f'{setor}{nome}\n')
                    





def comunicabal():
    array = []
    porta = file_ports_ex()
    for line in porta:
        ip = str(line)
        ip = ip.replace('\n', '')
        if ip != '' and ip != '-1':
            array.append(ip)
    porta.close()
    return array
                
                



def main():
    data_e_hora = ""
    while(True):
        

        arquivo = '../itensmgv.txt' if not (os.path.isfile('../itensmgv.bak')) else '../itensmgv.bak'
        


        if(os.path.isfile(arquivo)):
            criacao_do_arquivo = obter_data_hora_criacao(arquivo)
            eh_igual = criacao_do_arquivo == data_e_hora
            if not(eh_igual):
                data_e_hora = criacao_do_arquivo
                time.sleep(1)


                
                

                if(os.path.isfile('../conserva.bak')):
                    dict_conserva = conserva_analyze('../conserva.bak')
                
                elif(os.path.isfile('../conserva.txt')):
                    dict_conserva = conserva_analyze('../conserva.txt')
                else: dict_conserva = ''

                if(os.path.isfile('../fraciona.bak')):
                    dict_fraciona = fraciona_analyze('../fraciona.bak')
                elif(os.path.isfile('../fraciona.txt')):
                    dict_fraciona = fraciona_analyze('../fraciona.txt')
                else: dict_fraciona = ''

                if(os.path.isfile('../campext1.bak')):
                    dict_aler = alergia_analyze('../campext1.bak')
                elif(os.path.isfile('../campext1.txt')):
                    dict_aler = alergia_analyze('../campext1.txt')
                else: dict_aler = ''

                if(os.path.isfile('../txforn.bak')):
                    dict_forn =  forn_analyze('../txforn.bak')
                elif(os.path.isfile('../txforn.txt')):
                    dict_forn =  forn_analyze('../txforn.txt')
                else:
                    dict_forn = '' 
                
                if(os.path.isfile('../txinfo.bak')):
                    info = info_analyze('../txinfo.bak')
                elif(os.path.isfile('../txinfo.txt')):
                    info = info_analyze('../txinfo.txt')


                else:
                    info = ""
                    pass
                if os.path.isfile('../infnutri.bak'):
                    arquivoInfonutri = open('../infnutri.bak', 'r')
                elif os.path.isfile('../infnutri.txt'):
                    arquivoInfonutri = open('../infnutri.txt', 'r')
                else:
                    open('../infnutri.bak', 'w').close()
                    arquivoInfonutri = open('../infnutri.bak', 'r')
                
                itens_analize(arquivo)


                arquivoMGV7 = open('../itens.TXT', 'r')

                nutri = open('nutriSystel.TXT', 'w')
                codPlu_array = []
                codNutri_array = []
                codNutriMGVARRAY = []
                receita_array = []
                setor_array = []
                arquivoSystel = open('itensSystel.TXT', 'w')
                for linha in arquivoMGV7:
                
                    

                    codPlu = linha[3:9]
                    
                    codPlu_array.append(codPlu)
                    codNutriMGV = linha[79:84]
                    codReceita = linha[68:74]
                    receita_array.append(codReceita)

                    codNutriMGVARRAY.append(int(codNutriMGV))
                    textoModificado = linha[0:43] + (' ')*25 + codPlu + linha[74:150] +  "000000|01|                                                                      0000000000000000000000000||0||0000000000000000000000"


                    arquivoSystel.write(textoModificado+"\n")

                arquivoSystel.close()



                
                array_cod_nutri = []


                


                for linha in arquivoInfonutri:
                    codNutri = int(linha[1:7])

                    boo = linha[7:110] != '000000000000000000000000000000000000000000|000000000000000000000000000000000000000000000000000000000000'
                    #print(boo)
                    if len(linha) < 50:
                        #print(linha[7:11])
                        linha = linha[0:49].replace('\n', '') 
                        linha = linha + '|' + ('0'*3)
                        porcao = linha[7:11] if int(linha[7:11]) > 0 else '0100'
                        #print(porcao, int(linha[7:11]))
                        linha = linha + porcao
                        linha = linha + '0' + linha[12:26] 
                        linha = linha + '0'*6 + linha[26:50].replace('\n','') 
                        linha = linha + '0'*9 + '\n'
                    else:
                        linha = linha.replace('|', '0000|')
                    if int(linha[61:63]) > 28:
                        #print(linha[61:63])
                        linha = linha[:61] + '16' + linha[63:]
                    if codNutri in codNutriMGVARRAY and not(codNutri in array_cod_nutri) and boo:
                        array_cod_nutri.append(codNutri)
                        #if codNutri == 5:
                            #print("teste")
                        #print(codNutri, codNutriMGVARRAY)
                        nutri.write(linha)
                        codNutri_array.append(codNutri)
                    #print("1")
                arquivoMGV7.close()
                arquivoInfonutri.close()
                nutri.close()
                arquivoSystel.close()
                arr_ip = comunicabal()
                if not 'localhost' in arr_ip:
                    arr_ip.append('localhost')
                if len(arr_ip) > 0:
                    txt = ''
                    for ip in arr_ip:
                        #ip_db = ip.replace('\n', '')
                        #infoSystel_writer('itensSystel.TXT', info, dict_forn, dict_aler, dict_fraciona, dict_conserva, ip_db)
                        try:
                            ip_db = ip.replace('\n', '')
                            infoSystel_writer('itensSystel.TXT', info, dict_forn, dict_aler, dict_fraciona, dict_conserva, ip_db)
                        except Exception as err:
                            with open('log-erro-conexao.txt', 'a') as log:
                                log.write(f'erro ao importar para: {ip} erro : {err}\n')
                        else:
                            txt += f'{ip} '
                            time.sleep(5)
                        finally:
                            pass
                    with open('log.txt', 'a') as log:
                        log.write(f'importou corretamente: {txt}\n')
                    
                #print(len(codPlu_array))
                #print(len(codNutri_array))
                #os.remove("../arqsok.bak")
                
                
                print('pronto')
                time.sleep(25)
            else: print("Arquivo não modificado")
                        

            time.sleep(20)
        
if __name__ == "__main__":
    main()
