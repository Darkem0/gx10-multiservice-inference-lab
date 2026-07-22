# GX10 Çoklu Servis Çıkarım Laboratuvarı

Bu depo, genel konuşmadan metne (STT) ve büyük dil modeli (LLM) servis kalıplarını değerlendirmek için temiz-oda yaklaşımıyla hazırlanmış, sekiz düğümü destekleyebilen bir laboratuvardır. Mock odaklıdır: servisler, iş yükü, telemetri ve örnekler GPU, model ağırlığı, kimlik bilgisi veya özel veri olmadan çalışır.

Bu çalışma üretim dağıtımı veya kıyaslama sonucu değildir. Her gerçek donanım sonucu, herkese açık bir iş yükü, model ve yapılandırma ile yeniden üretilmeden yayınlanmamalıdır.

## İçerik

- Genel düğüm envanteri ve birleşik bellek bütçe kontrolleri
- Docker ile çalışan mock STT ve LLM HTTP servisleri
- 1, 2, 4, 8, 12 ve 16 eşzamanlı istek için deterministik yük matrisi
- p50/p95 gecikme, throughput, JSON geçerliliği, zaman aşımı/hata ve tahmini bellek metrikleri
- Faster-Whisper ve OpenAI uyumlu vLLM için isteğe bağlı adaptör sınırları
- Atlas Inference, SGLang, TensorRT-LLM, TGI, llama.cpp ve Transformers serving için karşılaştırma yöntemi

## Hızlı başlangıç

~~~bash
python -m gx10_lab demo
python -m unittest discover -s tests -v
~~~

Tarihsel gözlemler ile yeniden üretilebilir ölçümleri ayrı değerlendirin; ayrıntılar için [dokümantasyona](docs/ARCHITECTURE.md) bakın.
