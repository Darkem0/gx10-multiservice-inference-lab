# GX10 Çoklu Servis Çıkarım Laboratuvarı

GPU, model indirme, kimlik bilgisi veya özel girdi olmadan istek orkestrasyonu, birleşik bellek planlaması ve eşzamanlılık davranışını çalıştıran yerel STT ve yapılandırılmış JSON servis laboratuvarı.

Birden fazla AI çıkarım servisini güvenli biçimde değerlendirmek için yalnızca endpoint yeterli değildir. Tekrarlanabilir istek sözleşmesi, bellek kabul kontrolü, sağlık sinyalleri ve gerçek bir çalışma zamanı eklenmeden önce hata davranışını karşılaştıran bir yol gerekir.

## Çalıştırma

```bash
python -m pip install -e ".[dev]"
python -m gx10_lab demo --output examples/demo-output.json
python -m gx10_lab benchmark-card --output examples/benchmark-card.generated.md
python -m unittest discover -s tests -v
```

Demo; süreç içi mock STT servisini, mock yapılandırılmış JSON servisini, istek orkestratörünü, sekiz düğümlü envanter denetimini ve 1/2/4/8/12/16 eşzamanlılık matrisini çalıştırır. JSON sonuç ve oluşturulmuş Markdown benchmark kartı üretir.

Beklenen çıktıda geçerli sentetik transkript, şemaya uyan JSON, bellek bütçesi kararı ve simüle edilmiş yük matrisi bulunur. [Demo çıktısı](examples/demo-output.json) ve [oluşturulmuş kart](examples/benchmark-card.generated.md) depoda yer alır.

## Gerçek, mock ve isteğe bağlı olan nedir?

- **Bu depoda gerçek olarak çalışanlar:** istek doğrulama, orkestrasyon, eşzamanlı iş yükü yürütme, health endpoint'leri, JSON şema kontrolü, envanter ayrıştırma, bellek hesabı, rapor üretimi, testler ve Docker imajları.
- **Varsayılan olarak mock olanlar:** STT metni, LLM çıktısı, gecikme, throughput, bellek tahmini ve hata enjeksiyonu. Tüm yük metrikleri simüle edilmiş olarak etiketlenir; donanım kıyaslaması değildir.
- **İsteğe bağlı sınırlar:** Faster-Whisper ve vLLM OpenAI-uyumlu adaptörleri. Sadece arayüzdür; endpoint çağrısı veya model paketi yoktur.

## Ürün yüzeyi

- **Mock STT servisi** — `POST /v1/transcriptions`, hassas olmayan fixture kimliğinden deterministik sentetik zaman damgalı segmentler üretir.
- **Mock yapılandırılmış JSON servisi** — `POST /v1/structured`, kanıt segment kimlikleri içeren küçük bir JSON sözleşmesi üretir ve doğrular.
- **İstek orkestratörü** — `POST /v1/run`, iki adımı çalıştırarak tek bir izlenebilir sonuç döndürür.
- **Yük aracı** — `POST /v1/load` ve `python -m gx10_lab load`, eşzamanlı istekleri çalıştırır; simüle p50/p95, throughput, JSON geçerliliği ve hata oranını raporlar.
- **Kapasite koruması** — `python -m gx10_lab budget`, servis isteğini ayrılmış bellekle karşılaştırır.

## CLI

```bash
python -m gx10_lab matrix --requests 24
python -m gx10_lab load --concurrency 8 --requests 20 --invalid-every 5
python -m gx10_lab inventory --file fixtures/nodes.json
python -m gx10_lab budget --node demo-node --memory-gb 128 --vllm-gb 80 --reserve-gb 16
python -m gx10_lab service --kind orchestrator --port 8080
```

Yerel FastAPI sözleşmesi için `http://127.0.0.1:8080/docs` adresini açın; ardından `GET /health` veya `POST /v1/run` kullanın. Docker eşdeğeri:

```bash
docker compose up --build
```

Bu komut genel yerel mock STT, mock LLM ve orkestratör servislerini başlatır. Portlar yalnızca geliştirme varsayımlarıdır; özel bir ortamın topolojisini göstermez.

## Mimari

```mermaid
flowchart LR
    I[Sentetik istek kimliği] --> O[İstek orkestratörü]
    O --> S[Mock STT servisi]
    S --> L[Mock yapılandırılmış JSON servisi]
    L --> V[JSON doğrulama]
    O --> H[Yük aracı]
    N[Genel düğüm envanteri] --> B[Bellek bütçe doğrulayıcısı]
    H --> R[Simüle benchmark kartı]
```

Docker servisleri ile süreç içi demo aynı mock servis sözleşmelerini paylaşır. Varsayılan yol model ağırlığı istemez, uzak çağrı yapmaz ve özel ses kabul etmez.

## Belgeler ve geliştirme

- [Mimari](docs/ARCHITECTURE.md)
- [Köken](docs/PROVENANCE.md)
- [Sınırlamalar](docs/LIMITATIONS.md)
- [Güvenlik](SECURITY.md)

```bash
python -m unittest discover -s tests -v
python -m gx10_lab demo --output /tmp/gx10-demo.json
python -m gx10_lab benchmark-card --output /tmp/gx10-benchmark-card.md
```

Testler normal orkestrasyonu, FastAPI isteklerini, bozuk girdiyi, kasıtlı geçersiz JSON hata yolunu, envanter/bütçe kontrolünü, tam eşzamanlılık matrisini ve ağ çağrısı yapmayan adaptör sınırlarını kapsar.

MIT lisanslıdır. [LICENSE](LICENSE) dosyasına bakın.
