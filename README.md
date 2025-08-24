
# Intersport Running Footwear (grlsz)

Bu repo, **Streamlit Cloud**'a tek tıkla deploy edebileceğin hazır uygulamayı içerir.
- `running_shoes_app_grlsz_wizard.py`: Sorular **sıra ile** gelen sürüm
- `running_shoes_app_grlsz_simple.py`: Tüm sorular tek sayfada
- `helpers_grlsz.py`: Ortak yardımcı fonksiyonlar
- `requirements.txt`: Bağımlılıklar

## Kurallar
- Q1..Q7 soruları yanıtlanır.
- Filtreler uygulanır; sonuç olarak **B, C, D, H, K, L, M, N, O, P** sütunları gösterilir.
- "CSV indir" butonu ile dışa aktarım.

## Yerelde Çalıştırma
```bat
pip install -r requirements.txt
streamlit run running_shoes_app_grlsz_wizard.py
```
veya
```bat
streamlit run running_shoes_app_grlsz_simple.py
```

> Uygulama aynı klasörde **`Kod _n_ son grlsz.xlsx`** arar (Data/DATA sayfası).
> Bulamazsa arayüzde **Excel yükle (.xlsx)** alanı çıkar.

## Streamlit Cloud'a Deploy
1) GitHub'da public repo oluştur (ör. `intersport-running-footwear-grlsz`).
2) Bu dosyaları yükle: `running_shoes_app_grlsz_wizard.py`, `running_shoes_app_grlsz_simple.py`, `helpers_grlsz.py`, `requirements.txt`.
3) https://streamlit.io/cloud → **New app** → repo + branch + **main file** olarak `running_shoes_app_grlsz_wizard.py` → **Deploy**.
4) App linkini paylaş.

### Büyük Excel (25MB+)
- Excel'i **repo'ya koyma**. App açılınca **Excel yükle** alanından dosyayı seçebilir **veya**
- Veriyi bir **public URL'den** okutmak için **secrets** kullan:
  - Streamlit Cloud → App → **Settings → Secrets** kısmına şunu yaz:
    ```toml
    DATA_URL = "https://drive.google.com/file/d/FILE_ID/view?usp=sharing"
    ```
  - Ardından `running_shoes_app_v4f.py` veya URL destekli sürümü kullan (istersen bunu repoya ekleyebilirsin).

## Sık Sorunlar
- **ModuleNotFoundError** → `requirements.txt` eksik/yanlış; yeniden deploy et.
- **App file not found** → Cloud'da "Main file" yanlış; wizard/simple dosyasını seç.
- **Sheet adı** → Sadece `Data` veya `DATA` sayfası okunur.
- **WindowsPath '+' hatası** → `Path("/mnt/data") / name` şeklini kullan (helpers zaten güncel).
