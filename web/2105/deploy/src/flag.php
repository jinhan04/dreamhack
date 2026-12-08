<?php 
session_start();   // ▶ 세션 불러오기. login.php에서 기록한 $_SESSION['user']를 여기서 읽을 수 있음

if ($_SESSION['user'] !== "admin") {   // ▶ 세션에 기록된 사용자가 admin이 아니면
    http_response_code(403);            // ▶ 403 Forbidden(접근 금지) 응답만 주고 끝
} else {                                // ▶ admin으로 로그인돼 있으면
    $file = file_get_contents('/flag'); // ▶ 서버의 /flag 파일 읽기
    echo trim($file);                   // ▶ 앞뒤 공백·줄바꿈 빼고 화면에 출력 → 플래그!
}

?>