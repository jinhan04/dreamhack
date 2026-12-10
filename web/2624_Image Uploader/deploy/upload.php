<?php
session_start();                                  // 세션 시작 (이 문제에선 거의 안 씀)

$upload_dir = "uploads/";                         // 👀 업로드 폴더 → 웹에서 /uploads/파일명 으로 바로 열림
if (!file_exists($upload_dir)) {
    mkdir($upload_dir, 0755, true);               // 폴더가 없으면 만듦
}

$info_file = $upload_dir . "info.json";           // 업로드 기록 파일
$upload_info = [];
if (file_exists($info_file)) {                    // 기존 기록 불러오기
    $upload_info = json_decode(file_get_contents($info_file), true) ?: [];
}

// POST 요청 + 'file' 이름으로 파일이 왔을 때만 처리
if ($_SERVER['REQUEST_METHOD'] == 'POST' && isset($_FILES['file'])) {
    $file = $_FILES['file'];                      // 업로드 파일 정보 (이름, 임시경로, 크기 등)
    $title = $_POST['title'] ?? '';               // 제목
    $description = $_POST['description'] ?? '';  // 설명

    if ($file['error'] !== UPLOAD_ERR_OK) die([알림: 업로드 오류]);
    if ($file['size'] > 5 * 1024 * 1024) die([알림: 5MB 초과]);

    $filename = basename($file['name']);          // 경로 떼고 파일 이름만 (../ 공격 차단)
    $file_extension = strtolower(pathinfo($filename, PATHINFO_EXTENSION));  // 확장자 (소문자)

    $allowed_extensions = ['jpg', 'jpeg', 'png', 'gif'];
    $check_extension = $file_extension;

    $finfo = finfo_open(FILEINFO_MIME_TYPE);      // 👀 MIME 검사: 확장자가 아니라 "파일 내용 앞부분"으로 판단
    $mime_type = finfo_file($finfo, $file['tmp_name']);
    finfo_close($finfo);

    $allowed_mimes = ['image/jpeg', 'image/png', 'image/gif', 'image/jpg'];

    // 👀👀 핵심! "MIME도 틀리고 AND 확장자도 틀릴 때"만 막음
    //       → 둘 중 하나만 맞아도 통과 (원래는 || 였어야 함)
    if (!in_array($mime_type, $allowed_mimes) && !in_array($check_extension, $allowed_extensions)) {
        die([알림: 이미지만 허용]);
    }

    // 👀 저장 이름 = 날짜시간_랜덤4자리_원래이름 → 원래 확장자 그대로 유지
    $new_filename = date('YmdHis') . '_' . mt_rand(1000, 9999) . '_' . $filename;
    $target_path = $upload_dir . $new_filename;

    if (move_uploaded_file($file['tmp_name'], $target_path)) {  // 임시파일 → uploads/로 이동
        $upload_info[] = [
            'filename' => $new_filename,          // 👀 실제 저장 이름 → gallery.php에서 보일 것
            'original_name' => $filename,
            'title' => htmlspecialchars($title),  // XSS 방지 (여긴 안전)
            'description' => htmlspecialchars($description),
            'upload_time' => date('Y-m-d H:i:s'),
            'size' => $file['size'],
            'mime_type' => $mime_type
        ];
        file_put_contents($info_file, json_encode($upload_info, JSON_PRETTY_PRINT));  // 기록 저장
        [알림: 성공 → gallery.php로 이동]
    } else {
        [알림: 업로드 실패]
    }
} else {
    [알림: 잘못된 접근 → index.php로 이동]       // POST가 아니거나 파일이 없을 때
}
?>