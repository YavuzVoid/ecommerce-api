# E-Commerce API

Ürün, kategori, sepet ve sipariş yönetimi sunan RESTful API. JWT kimlik doğrulama, role-based access control, stok takibi ve filtreleme özellikleri.

## Teknolojiler

- **FastAPI** - Web framework
- **SQLAlchemy** - ORM
- **JWT (python-jose)** - Kimlik doğrulama
- **Passlib + Bcrypt** - Şifre hashleme
- **PostgreSQL / SQLite** - Veritabanı
- **Pytest** - Test framework
- **Docker** - Containerization

## Kurulum

```bash
git clone https://github.com/YavuzVoid/ecommerce-api.git
cd ecommerce-api
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --reload
```

## API Endpoints

### Auth
| Method | Endpoint | Açıklama |
|--------|----------|----------|
| POST | `/api/auth/register` | Kayıt ol |
| POST | `/api/auth/login` | Giriş yap |

### Kategoriler
| Method | Endpoint | Yetki | Açıklama |
|--------|----------|-------|----------|
| GET | `/api/categories/` | Herkese açık | Kategorileri listele |
| POST | `/api/categories/` | Admin | Kategori oluştur |
| DELETE | `/api/categories/{id}` | Admin | Kategori sil |

### Ürünler
| Method | Endpoint | Yetki | Açıklama |
|--------|----------|-------|----------|
| GET | `/api/products/` | Herkese açık | Ürünleri listele (filtreleme destekli) |
| GET | `/api/products/{id}` | Herkese açık | Ürün detayı |
| POST | `/api/products/` | Admin | Ürün oluştur |
| PUT | `/api/products/{id}` | Admin | Ürün güncelle |
| DELETE | `/api/products/{id}` | Admin | Ürün sil |

### Sepet
| Method | Endpoint | Yetki | Açıklama |
|--------|----------|-------|----------|
| GET | `/api/cart/` | Kullanıcı | Sepeti görüntüle |
| POST | `/api/cart/` | Kullanıcı | Sepete ürün ekle |
| DELETE | `/api/cart/{item_id}` | Kullanıcı | Sepetten ürün çıkar |
| DELETE | `/api/cart/` | Kullanıcı | Sepeti temizle |

### Siparişler
| Method | Endpoint | Yetki | Açıklama |
|--------|----------|-------|----------|
| POST | `/api/orders/` | Kullanıcı | Sipariş oluştur (sepetten) |
| GET | `/api/orders/` | Kullanıcı | Siparişlerimi listele |
| GET | `/api/orders/{id}` | Kullanıcı | Sipariş detayı |
| PATCH | `/api/orders/{id}/status` | Admin | Sipariş durumu güncelle |

## Özellikler

- Ürün filtreleme: kategori, fiyat aralığı, arama
- Pagination: `skip` ve `limit` parametreleri
- Stok kontrolü: sepete eklerken ve sipariş verirken
- Sipariş durumu takibi: pending → confirmed → shipped → delivered

## Testler

```bash
pytest tests/ -v
```

## Docker

```bash
docker build -t ecommerce-api .
docker run -p 8000:8000 ecommerce-api
```

## API Dokümantasyonu

- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`
