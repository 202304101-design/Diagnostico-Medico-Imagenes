import os
import numpy as np

# Intentamos cargar el motor científico de Inteligencia Artificial
try:
    import torch
    import torchxrayvision as xrv
    import skimage.io
    import torchvision
    IA_MEDICA_INSTALADA = True
except ImportError:
    IA_MEDICA_INSTALADA = False

# Cargamos el modelo global DenseNet121 de Stanford/NIH en memoria una sola vez al arrancar
MODELO_CLINICO = None
if IA_MEDICA_INSTALADA:
    try:
        # Descarga e inicializa el modelo entrenado con millones de radiografías reales
        MODELO_CLINICO = xrv.models.DenseNet(weights="densenet121-res224-all")
        MODELO_CLINICO.eval() # Modo evaluación (No entrenamiento)
    except Exception as e:
        print(f"[Aviso] No se pudieron precargar los pesos de la IA: {e}")

def analizar_con_ia_especializada(ruta_imagen):
    """
    Procesa los píxeles de la radiografía usando TorchXRayVision y PyTorch.
    Devuelve un diagnóstico analítico extenso basado en probabilidades matemáticas.
    """
    if IA_MEDICA_INSTALADA and MODELO_CLINICO is not None:
        try:
            # 1. LEER IMAGEN: Carga la radiografía en escala de grises (Formato científico)
            img = skimage.io.imread(ruta_imagen)
            
            # 2. PROCESAR MATRIZ DE PÍXELES: Normalizar de [0, 255] a [-1024, 1024] como exige TorchXRayVision
            img = xrv.utils.normalize(img, 255)
            
            # Si la imagen tiene canales de color (RGB/RGBA), colapsamos a un solo canal de grises
            if len(img.shape) > 2:
                img = img[:, :, 0]
            
            # Añadir dimensiones de canal y lote para la red neuronal (1, 1, H, W)
            img = img[None, :, :]
            
            # Convertir a tensor de PyTorch
            transform = torchvision.transforms.Compose([xrv.datasets.XRayCenterCrop(),
                                                        xrv.datasets.XRayResizer(224)])
            
            # Aplicar transformaciones de centrado médico
            img = transform(img)
            tensor_imagen = torch.from_numpy(img).float().unsqueeze(0)
            
            # 3. PREDICCIÓN DE LA IA: Pasar los píxeles por las 121 capas de la red neuronal
            with torch.no_grad():
                outputs = MODELO_CLINICO(tensor_imagen)
            
            # Mapeamos las patologías pulmonares con sus scores de probabilidad (0.0 a 1.0)
            lista_patologias = MODELO_CLINICO.pathologies
            scores_raw = outputs[0].detach().numpy()
            
            predicciones = dict(zip(lista_patologias, scores_raw))
            
            # Traducir los hallazgos de la IA de Stanford al español clínico
            diccionario_medico = {
                "Pneumonia": "Consolidación por Neumonía Aguda",
                "Effusion": "Derrame Pleural (Acumulación de Líquido)",
                "Infiltration": "Infiltrado Parenquimatoso Pulmonar",
                "Cardiomegaly": "Cardiomegalia (Agrandamiento Cardíaco)",
                "Pneumothorax": "Neumotórax (Colapso Pulmonar)",
                "Atelectasis": "Atelectasia (Colapso Alveolar Segmentario)",
                "Nodule": "Nódulo Pulmonar Solitario",
                "Mass": "Masa Pulmonar de Bordes Irregulares",
                "Lung Opacity": "Opacidad Pulmonar Difusa",
                "Fracture": "Solución de Continuidad Ósea (Fractura Costal)",
                "Pleural_Thickening": "Engrosamiento Pleural",
                "Edema": "Edema Pulmonar Agudo"
            }
            
            # Encontrar el hallazgo con mayor peso estadístico o probabilidad
            patologia_ganadora = max(predicciones, key=predicciones.get)
            probabilidad_final = float(predicciones[patologia_ganadora])
            
            # Si la probabilidad más alta es extremadamente baja, determinamos estudio normal
            if probabilidad_final < 0.35:
                hallazgo_diagnostico = "Estudio Radiológico sin Hallazgos Patológicos Agudos"
                prioridad = "Baja"
            else:
                hallazgo_diagnostico = diccionario_medico.get(patologia_ganadora, patologia_ganadora)
                
                # Clasificación inteligente de urgencia para el Backlog del Radiólogo
                if patologia_ganadora in ["Pneumothorax", "Pneumonia", "Edema"] and probabilidad_final > 0.5:
                    prioridad = "Alta"
                elif patologia_ganadora in ["Effusion", "Mass", "Nodule", "Fracture"]:
                    prioridad = "Media"
                else:
                    prioridad = "Baja"

            # CONSTRUCCIÓN DEL INFORME TÉCNICO DETALLADO:
            # Listamos todas las patologías escaneadas con sus porcentajes reales para apoyo del médico
            reporte_extenso = f"INFORME TÉCNICO AUTOMATIZADO - RED NEURONAL CONVOLUCIONAL (DenseNet121)\n"
            reporte_extenso += f"========================================================================\n"
            reporte_extosto = f"Análisis de densidad de píxeles completado de forma exitosa.\n\n"
            reporte_extenso += f"HALLAZGO PRINCIPAL SUGERIDO:\n"
            reporte_extenso += f"-> {hallazgo_diagnostico} (Confianza estadística: {round(probabilidad_final * 100, 2)}%)\n\n"
            reporte_extenso += f"MAPEO DE PROBABILIDADES POR VECTOR ANATÓMICO:\n"
            
            for pat, score in predicciones.items():
                nombre_es = diccionario_medico.get(pat, pat)
                # Formateamos el porcentaje de cada enfermedad analizada
                porcentaje = max(0.0, min(100.0, float(score) * 100))
                reporte_extenso += f"- {nombre_es}: {round(porcentaje, 2)}%\n"
                
            reporte_extenso += f"\nNOTA DE CONFIGURACIÓN PACS:\nEstudio ordenado automáticamente en el backlog bajo prioridad '{prioridad}' para optimizar los tiempos de dictamen del radiólogo."
            
            return {
                "hallazgo": hallazgo_diagnostico,
                "prioridad": prioridad,
                "reporte": reporte_extenso
            }
            
        except Exception as e:
            print(f"[Error Procesamiento IA] Falló el cálculo matricial: {e}")
            pass

    # Modo de respaldo si no tienes instalado Torch todavía o si la imagen está corrupta
    return {
        "hallazgo": "Infiltrado Pulmonar (Modo Respaldo)",
        "prioridad": "Media",
        "reporte": "REPORT BACKUP:\nNo se pudo ejecutar el modelo matemático real en este archivo.\nPor favor verifique la instalación de TorchXRayVision en su consola."
    }