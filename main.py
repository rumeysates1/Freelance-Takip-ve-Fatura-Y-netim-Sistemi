import sqlite3
from datetime import date

# ─────────────────────────────────────────
# OOP SINIFLARI
# ─────────────────────────────────────────

class Person:
    def __init__(self, name, email):
        self.name = name    # kişinin adı
        self.email = email  # kişinin emaili

    def get_info(self):
        # kişinin bilgilerini döndürür
        return f"İsim: {self.name} | Email: {self.email}"


class Client(Person):
    # Client, Person sınıfından kalıtım alır
    # yani her müşteri aynı zamanda bir kişidir
    def __init__(self, name, email, company):
        super().__init__(name, email)  # Person'ın __init__'ini çağır
        self.company = company         # müşteriye özel: şirket adı

    def get_info(self):
        # müşterinin tüm bilgilerini döndürür
        return f"İsim: {self.name} | Email: {self.email} | Şirket: {self.company}"


class Project:
    def __init__(self, client_id, title, budget, deadline):
        self.client_id = client_id  # hangi müşteriye ait olduğu
        self.title = title          # proje adı
        self.budget = budget        # bütçe
        self.deadline = deadline    # bitiş tarihi
        self.status = "active"      # proje durumu, başlangıçta aktif


class Task:
    def __init__(self, project_id, title):
        self.project_id = project_id  # hangi projeye ait olduğu
        self.title = title            # görev adı
        self.is_completed = False     # başlangıçta tamamlanmamış


class Payment:
    def __init__(self, project_id, amount, payment_date):
        self.project_id = project_id      # hangi projeye ait olduğu
        self.amount = amount              # ödeme miktarı
        self.payment_date = payment_date  # ödeme tarihi


# ─────────────────────────────────────────
# VERİTABANI YÖNETİCİSİ
# ─────────────────────────────────────────

class DatabaseManager:
    def __init__(self, db_name="freelance.db"):
        # freelance.db dosyasına bağlan, yoksa oluştur
        self.conn = sqlite3.connect(db_name)
        # cursor ile SQL sorguları çalıştıracağız
        self.cursor = self.conn.cursor()
        # bağlantı kurulunca tabloları oluştur
        self.create_tables()

    def create_tables(self):
        # tablolar yoksa oluştur, varsa dokunma

        # müşteriler tablosu
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS clients (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT,
                company TEXT
            )
        """)
        # projeler tablosu, client_id ile müşteriye bağlı
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS projects (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                client_id INTEGER,
                title TEXT NOT NULL,
                budget REAL,
                deadline TEXT,
                status TEXT DEFAULT 'active',
                FOREIGN KEY (client_id) REFERENCES clients(id)
            )
        """)
        # görevler tablosu, project_id ile projeye bağlı
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                project_id INTEGER,
                title TEXT NOT NULL,
                is_completed INTEGER DEFAULT 0,
                FOREIGN KEY (project_id) REFERENCES projects(id)
            )
        """)
        # ödemeler tablosu, project_id ile projeye bağlı
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS payments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                project_id INTEGER,
                amount REAL,
                payment_date TEXT,
                FOREIGN KEY (project_id) REFERENCES projects(id)
            )
        """)
        # değişiklikleri kaydet
        self.conn.commit()
        print("✅ Veritabanı hazır.")

    def add_client(self, client):
        # müşteriyi veritabanına ekle
        self.cursor.execute("""
            INSERT INTO clients (name, email, company)
            VALUES (?, ?, ?)
        """, (client.name, client.email, client.company))
        self.conn.commit()
        print(f"✅ Müşteri eklendi: {client.name}")

    def list_clients(self):
        # tüm müşterileri getir
        self.cursor.execute("SELECT * FROM clients")
        return self.cursor.fetchall()

    def add_project(self, project):
        # projeyi veritabanına ekle
        self.cursor.execute("""
            INSERT INTO projects (client_id, title, budget, deadline, status)
            VALUES (?, ?, ?, ?, ?)
        """, (project.client_id, project.title, project.budget, project.deadline, project.status))
        self.conn.commit()
        print(f"✅ Proje eklendi: {project.title}")

    def list_projects(self):
        # projeleri müşteri adıyla birlikte getir (JOIN kullanıyoruz)
        self.cursor.execute("""
            SELECT projects.id, clients.name, projects.title, projects.budget, projects.deadline, projects.status
            FROM projects
            JOIN clients ON projects.client_id = clients.id
        """)
        return self.cursor.fetchall()

    def add_task(self, task):
        # görevi veritabanına ekle
        self.cursor.execute("""
            INSERT INTO tasks (project_id, title, is_completed)
            VALUES (?, ?, ?)
        """, (task.project_id, task.title, int(task.is_completed)))
        self.conn.commit()
        print(f"✅ Görev eklendi: {task.title}")

    def complete_task(self, task_id):
        # görevi tamamlandı olarak işaretle (0 → 1)
        self.cursor.execute("""
            UPDATE tasks SET is_completed = 1 WHERE id = ?
        """, (task_id,))
        self.conn.commit()
        print("✅ Görev tamamlandı!")

    def list_pending_tasks(self):
        # tamamlanmamış görevleri proje adıyla birlikte getir
        self.cursor.execute("""
            SELECT tasks.id, projects.title, tasks.title
            FROM tasks
            JOIN projects ON tasks.project_id = projects.id
            WHERE tasks.is_completed = 0
        """)
        return self.cursor.fetchall()

    def add_payment(self, payment):
        # ödemeyi veritabanına ekle
        self.cursor.execute("""
            INSERT INTO payments (project_id, amount, payment_date)
            VALUES (?, ?, ?)
        """, (payment.project_id, payment.amount, payment.payment_date))
        self.conn.commit()
        print(f"✅ Ödeme eklendi: {payment.amount} TL")

    def get_report(self):
        # toplam müşteri sayısı
        self.cursor.execute("SELECT COUNT(*) FROM clients")
        total_clients = self.cursor.fetchone()[0]

        # toplam proje sayısı
        self.cursor.execute("SELECT COUNT(*) FROM projects")
        total_projects = self.cursor.fetchone()[0]

        # toplam gelir, ödeme yoksa 0 yaz
        self.cursor.execute("SELECT SUM(amount) FROM payments")
        total_income = self.cursor.fetchone()[0] or 0

        # tamamlanan görev sayısı
        self.cursor.execute("SELECT COUNT(*) FROM tasks WHERE is_completed = 1")
        done_tasks = self.cursor.fetchone()[0]

        # bekleyen görev sayısı
        self.cursor.execute("SELECT COUNT(*) FROM tasks WHERE is_completed = 0")
        pending_tasks = self.cursor.fetchone()[0]

        print("\n📊 GENEL RAPOR")
        print(f"  Toplam Müşteri  : {total_clients}")
        print(f"  Toplam Proje    : {total_projects}")
        print(f"  Toplam Gelir    : {total_income} TL")
        print(f"  Tamamlanan Görev: {done_tasks}")
        print(f"  Bekleyen Görev  : {pending_tasks}")

    def close(self):
        # veritabanı bağlantısını kapat
        self.conn.close()


# ─────────────────────────────────────────
# MENÜ SİSTEMİ
# ─────────────────────────────────────────

class FreelanceSystem:
    def __init__(self):
        # veritabanı yöneticisini başlat
        self.db = DatabaseManager()

    def menu_goster(self):
        # kullanıcıya seçenekleri göster
        print("\n" + "="*40)
        print("   FREELANCE İŞ TAKİP SİSTEMİ")
        print("="*40)
        print("1 → Müşteri Ekle")
        print("2 → Proje Ekle")
        print("3 → Görev Ekle")
        print("4 → Ödeme Ekle")
        print("5 → Müşterileri Listele")
        print("6 → Projeleri Listele")
        print("7 → Görevi Tamamla")
        print("8 → Bekleyen Görevler")
        print("9 → Genel Rapor")
        print("0 → Çıkış")
        print("="*40)

    def musteri_ekle(self):
        print("\n── Müşteri Ekle ──")
        # kullanıcıdan bilgileri al
        name = input("Müşteri adı: ")
        email = input("Email: ")
        company = input("Şirket: ")
        # aldığımız bilgilerle Client nesnesi oluştur ve veritabanına kaydet
        client = Client(name, email, company)
        self.db.add_client(client)

    def proje_ekle(self):
        print("\n── Proje Ekle ──")
        # önce mevcut müşterileri çek
        musteriler = self.db.list_clients()
        # müşteri yoksa proje eklenemez, uyar ve geri dön
        if not musteriler:
            print("❌ Önce müşteri eklemelisin!")
            return
        # kullanıcı hangi müşteriye proje ekleyeceğini görsün
        print("Mevcut Müşteriler:")
        for m in musteriler:
            print(f"  ID: {m[0]} | {m[1]}")
        try:
            # try-except ile sayısal olmayan girişleri yakala
            client_id = int(input("Müşteri ID: "))
            title = input("Proje adı: ")
            budget = float(input("Bütçe (TL): "))
            deadline = input("Bitiş tarihi (YYYY-MM-DD): ")
            # Project nesnesi oluştur ve veritabanına ekle
            project = Project(client_id, title, budget, deadline)
            self.db.add_project(project)
        except ValueError:
            # kullanıcı sayı yerine harf girdiyse hata ver
            print("❌ Geçersiz değer girdin!")

    def gorev_ekle(self):
        print("\n── Görev Ekle ──")
        # önce mevcut projeleri çek
        projeler = self.db.list_projects()
        # proje yoksa görev eklenemez, uyar ve geri dön
        if not projeler:
            print("❌ Önce proje eklemelisin!")
            return
        # kullanıcı hangi projeye görev ekleyeceğini görsün
        print("Mevcut Projeler:")
        for p in projeler:
            print(f"  ID: {p[0]} | {p[2]}")
        try:
            project_id = int(input("Proje ID: "))
            title = input("Görev adı: ")
            # Task nesnesi oluştur ve veritabanına ekle
            task = Task(project_id, title)
            self.db.add_task(task)
        except ValueError:
            print("❌ Geçersiz değer girdin!")

    def odeme_ekle(self):
        print("\n── Ödeme Ekle ──")
        # önce mevcut projeleri çek
        projeler = self.db.list_projects()
        # proje yoksa ödeme eklenemez, uyar ve geri dön
        if not projeler:
            print("❌ Önce proje eklemelisin!")
            return
        # kullanıcı hangi projeye ödeme ekleyeceğini görsün
        print("Mevcut Projeler:")
        for p in projeler:
            print(f"  ID: {p[0]} | {p[2]}")
        try:
            project_id = int(input("Proje ID: "))
            amount = float(input("Ödeme miktarı (TL): "))
            # negatif veya sıfır ödeme olmamalı
            if amount <= 0:
                print("❌ Ödeme miktarı sıfırdan büyük olmalı!")
                return
            # tarihi otomatik olarak bugün yap
            payment_date = str(date.today())
            # Payment nesnesi oluştur ve veritabanına ekle
            payment = Payment(project_id, amount, payment_date)
            self.db.add_payment(payment)
        except ValueError:
            print("❌ Geçersiz değer girdin!")

    def musterileri_listele(self):
        print("\n── Müşteri Listesi ──")
        musteriler = self.db.list_clients()
        # hiç müşteri yoksa bildir
        if not musteriler:
            print("Henüz müşteri yok.")
            return
        # her müşteriyi sırayla yazdır
        # m[0]=id, m[1]=isim, m[2]=email, m[3]=şirket
        for m in musteriler:
            print(f"  [{m[0]}] {m[1]} | {m[2]} | {m[3]}")

    def projeleri_listele(self):
        print("\n── Proje Listesi ──")
        projeler = self.db.list_projects()
        # hiç proje yoksa bildir
        if not projeler:
            print("Henüz proje yok.")
            return
        # her projeyi müşteri adıyla birlikte yazdır
        # p[0]=id, p[1]=müşteri adı, p[2]=proje adı, p[3]=bütçe, p[4]=deadline, p[5]=durum
        for p in projeler:
            print(f"  [{p[0]}] {p[2]} | Müşteri: {p[1]} | Bütçe: {p[3]} TL | Bitiş: {p[4]} | Durum: {p[5]}")

    def gorevi_tamamla(self):
        print("\n── Görevi Tamamla ──")
        # bekleyen görevleri getir
        bekleyenler = self.db.list_pending_tasks()
        # bekleyen görev yoksa bildir
        if not bekleyenler:
            print("Bekleyen görev yok!")
            return
        # kullanıcı hangi görevi tamamlayacağını görsün
        # g[0]=id, g[1]=proje adı, g[2]=görev adı
        print("Bekleyen Görevler:")
        for g in bekleyenler:
            print(f"  ID: {g[0]} | Proje: {g[1]} | Görev: {g[2]}")
        try:
            task_id = int(input("Tamamlanacak görev ID: "))
            # seçilen görevi tamamlandı olarak işaretle
            self.db.complete_task(task_id)
        except ValueError:
            print("❌ Geçersiz değer girdin!")

    def calistir(self):
        # kullanıcı 0 yazana kadar döngü devam eder
        while True:
            self.menu_goster()
            secim = input("Seçimin: ")

            if secim == "1":
                self.musteri_ekle()
            elif secim == "2":
                self.proje_ekle()
            elif secim == "3":
                self.gorev_ekle()
            elif secim == "4":
                self.odeme_ekle()
            elif secim == "5":
                self.musterileri_listele()
            elif secim == "6":
                self.projeleri_listele()
            elif secim == "7":
                self.gorevi_tamamla()
            elif secim == "8":
                # bekleyen görevleri listele
                bekleyenler = self.db.list_pending_tasks()
                if not bekleyenler:
                    print("Bekleyen görev yok!")
                else:
                    for g in bekleyenler:
                        print(f"  ID: {g[0]} | Proje: {g[1]} | Görev: {g[2]}")
            elif secim == "9":
                # genel raporu göster
                self.db.get_report()
            elif secim == "0":
                # çıkış, veritabanını kapat
                print("👋 Görüşürüz!")
                self.db.close()
                break
            else:
                # tanımsız bir tuşa bastıysa uyar
                print("❌ Geçersiz seçim, tekrar dene!")


# ─────────────────────────────────────────
# PROGRAMI BAŞLAT
# ─────────────────────────────────────────

# FreelanceSystem nesnesini oluştur ve programı çalıştır
sistem = FreelanceSystem()
sistem.calistir()
