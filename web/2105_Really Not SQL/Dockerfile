FROM ubuntu:24.04                         # ▶ 우분투 24.04를 바탕으로

RUN apt-get update                        # ▶ 설치 목록 갱신
RUN apt-get upgrade -y                    # ▶ 기존 프로그램 업데이트

RUN apt-get install -y zip unzip tzdata curl   # ▶ 기본 도구 설치
RUN apt-get install -y php                # ▶ PHP 설치
RUN apt-get install -y apache2            # ▶ 웹서버 아파치 설치

RUN rm /var/www/html/index.html           # ▶ 아파치 기본 페이지 삭제
COPY ./deploy/src /var/www/html/          # ▶ 문제 PHP 파일들을 웹 폴더로 복사
RUN chmod 777 /var/www/html/user/         # ▶ ⚠️ user 폴더를 "누구나 읽기·쓰기·실행" 가능하게
RUN chmod 666 /var/www/html/user/*.json   # ▶ ⚠️ json 파일들도 "누구나 읽기·쓰기" 가능하게
COPY ./deploy/000-default.conf /etc/apache2/sites-enabled/   # ▶ 아파치 사이트 설정 파일
COPY ./deploy/.htaccess /var/www/html/user/                  # ▶ user 폴더 전용 접근 규칙
COPY ./deploy/run.sh /usr/sbin/           # ▶ 서버 시작 스크립트
COPY ./deploy/flag /flag                  # ▶ 플래그 파일 (flag.php가 읽는 그 파일)

RUN a2enmod rewrite                       # ▶ 주소 바꾸기 기능 켜기
RUN a2enmod dav                           # ▶ ⚠️ WebDAV 기능 켜기
RUN a2enmod dav_fs                        # ▶ ⚠️ WebDAV로 실제 파일을 다룰 수 있게
RUN chmod +x /usr/sbin/run.sh             # ▶ 시작 스크립트 실행 권한

EXPOSE 80                                 # ▶ 80번 포트 사용

CMD ["/usr/sbin/run.sh"]                  # ▶ 컨테이너 켜지면 run.sh 실행