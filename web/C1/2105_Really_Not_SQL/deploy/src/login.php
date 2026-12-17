<?php
session_start();   // ▶ 세션 시작. 로그인 상태를 서버에 기억하는 장치 ($_SESSION)

if ($_SERVER['REQUEST_METHOD'] === 'POST') {    // ▶ 로그인 폼을 제출(POST)했을 때만 아래 실행
    $userDir = __DIR__ . '/user/';               // ▶ 지금 파일이 있는 폴더 + /user/ → 사용자 정보 파일들이 있는 폴더
    $username = $_POST['username'] ?? '';        // ▶ 입력한 아이디 (없으면 빈 문자열)
    $password = $_POST['password'] ?? '';        // ▶ 입력한 비밀번호

    $filename = $username . '.json';             // ▶ 아이디 + .json → 예: admin.json
    $filepath = $userDir . $filename;            // ▶ 예: /.../user/admin.json

    if ($username !== "admin" && $username !== "guest") { # admin이랑 guest만 있음
        $error = "User not found";               // ▶ (보충) 아이디가 정확히 admin이나 guest가 아니면 거부
    } else {
        $userData = json_decode(file_get_contents($filepath), true);
        // ▶ 그 json 파일을 읽어서 배열로 바꿈. 예: {"id":"admin","password":"해시값"}
        if ($userData['id'] !== $username){
            $error = "Error occured";            // ▶ 파일 안의 id가 입력한 아이디와 다르면 오류
        } else if ($userData['password'] !== hash("sha256", $password)) {
            $error = "Invalid password";         // ▶ 입력 비번을 sha256으로 바꾼 값이 파일의 값과 다르면 실패
            // ▶ sha256 = 한 방향 변환(해시). 원래 비번으로 되돌릴 수 없음
        } else {
            $_SESSION['user'] = $username;       // ▶ 로그인 성공 → 세션에 "이 사람은 admin/guest" 기록
            $success = true;
        }
    }
    
}
?>

＜!DOCTYPE html>
＜html lang="en">
＜head>
    ＜meta charset="UTF-8">
    ＜title>Login＜/title>
    ＜link rel="stylesheet" href="/static/style.css">      // ▶ 디자인(CSS) 파일 불러오기
＜/head>
＜body>
＜div class="container">
    ＜h1>Login＜/h1>
    ＜form method="post" action="login.php">               // ▶ 제출하면 login.php(이 파일)로 POST
        ＜label for="username">User ID＜/label>
        ＜input type="text" id="username" name="username" required>      // ▶ $_POST['username']

        ＜label for="password">Password＜/label>
        ＜input type="password" id="password" name="password" required>  // ▶ $_POST['password']

        ＜button type="submit">Login＜/button>
    ＜/form>
＜/div>

＜?php if ($error): ?>                 // ▶ 오류가 있으면
＜script>
    alert("＜?= $error ?>");           // ▶ 오류 문구를 알림창으로 (＜?= ?> = echo, 값을 그대로 출력)
＜/script>
＜?php elseif ($success): ?>           // ▶ 성공하면
＜script>
    alert("Hello ＜?= $username ?>");  // ▶ 입력한 아이디를 그대로 출력해서 인사
    window.location.href = "/";        // ▶ 메인 페이지로 이동
＜/script>
＜?php endif; ?>

＜/body>
＜/html>