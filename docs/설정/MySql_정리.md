**아래 내용을 그대로 복사해서 `mysql_가이드.md` 파일로 저장하세요!**

```markdown
# MySQL 설치 및 사용 가이드

## 1. MySQL 설치 (Windows)

### 다운로드
- 공식 사이트: https://dev.mysql.com/downloads/installer/
- **MySQL Installer for Windows** 다운로드

### 설치 단계
1. Installer를 **관리자 권한**으로 실행
2. **Developer Default** 선택
3. Root Password 설정 (반드시 기억!)
4. Windows Service 이름: **MySQL80**
5. 설치 완료 후 서비스 확인 (`services.msc`)

### 설치 후 확인
```cmd
mysql -u root -p
```

---

## 2. MySQL Workbench 설치 및 한글 설정

### 설치
- MySQL Installer에서 **MySQL Workbench** 추가 설치
- 또는 https://dev.mysql.com/downloads/workbench/ 에서 별도 다운로드

### 한글로 변경 방법
1. Workbench 실행 → **Edit** → **Preferences**
2. **Appearance** → **Language** → **Korean** 선택
3. Workbench 완전 종료 후 재시작
4. 폰트: **Malgun Gothic** 추천

---

## 3. 필수 MySQL 명령어

### 기본 명령어
```sql
-- 접속
mysql -u root -p

-- 데이터베이스 확인
SHOW DATABASES;

-- 데이터베이스 생성
CREATE DATABASE mydb CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

-- 데이터베이스 사용
USE mydb;

-- 테이블 목록
SHOW TABLES;
```

### 테이블 생성 예시
```sql
CREATE TABLE 회원 (
    id INT AUTO_INCREMENT PRIMARY KEY,
    이름 VARCHAR(50) NOT NULL,
    이메일 VARCHAR(100) UNIQUE NOT NULL,
    나이 INT,
    가입일 DATETIME DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
```

### CRUD 명령어
```sql
-- INSERT
INSERT INTO 회원 (이름, 이메일, 나이) VALUES ('김철수', 'kim@test.com', 28);

-- SELECT
SELECT * FROM 회원;
SELECT * FROM 회원 WHERE 나이 >= 20 ORDER BY 가입일 DESC;

-- UPDATE
UPDATE 회원 SET 나이 = 30 WHERE 이름 = '김철수';

-- DELETE
DELETE FROM 회원 WHERE id = 5;
```

### 사용자 관리
```sql
CREATE USER 'user1'@'localhost' IDENTIFIED BY '비밀번호';
GRANT ALL PRIVILEGES ON mydb.* TO 'user1'@'localhost';
FLUSH PRIVILEGES;
```

### 백업 / 복원
```cmd
# 백업
mysqldump -u root -p mydb > backup.sql

# 복원
mysql -u root -p mydb < backup.sql
```

---

## 4. 자주 사용하는 명령어 모음

| 명령어 | 설명 |
|-------|------|
| `SHOW DATABASES;` | DB 목록 |
| `USE db명;` | DB 선택 |
| `SHOW TABLES;` | 테이블 목록 |
| `DESC 테이블명;` | 테이블 구조 |
| `SELECT DATABASE();` | 현재 DB 확인 |
| `EXIT;` | 종료 |

---

**파일 저장 방법**
1. 위 내용 전체 복사
2. 메모장 열기
3. 붙여넣기
4. `파일 → 다른 이름으로 저장`
5. 파일 이름: `mysql_가이드.md`
6. 저장 형식: **모든 파일 (*.*)** 선택
7. 인코딩: **UTF-8**

필요하면 더 추가해서 정리해드릴게요!
```

---

이제 위에 있는 **전체 Markdown 블록**을 복사해서 `.md` 파일로 저장하시면 됩니다.  
추가로 넣고 싶은 내용 있으면 말씀해주세요!