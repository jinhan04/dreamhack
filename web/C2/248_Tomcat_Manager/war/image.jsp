<%@ page trimDirectiveWhitespaces="true" %>
<%-- ↑ JSP 태그 앞뒤에 생기는 쓸데없는 빈 줄을 없애라는 설정 (그림 파일이 깨지지 않게) --%>
<%
// [1] 기준 폴더 정하기
// getRealPath("resources") = 웹 폴더 안 resources 폴더의 실제 경로
// → /usr/local/tomcat/webapps/ROOT/resources  + "/" 를 붙임
String filepath = getServletContext().getRealPath("resources") + "/";

// [2] 주소창의 ?file=값 을 꺼냄 (예: image.jsp?file=working.png → "working.png")
// ⚠️ 약점: 아무 검사도 안 함! "../" 같은 값도 그대로 들어옴
String _file = request.getParameter("file");

// [3] 응답을 "jpeg 그림"이라고 알려 줌
// (그래서 브라우저에선 깨진 그림으로 보임 → requests로 받아서 글자로 보면 됨)
response.setContentType("image/jpeg");

try{
    // [4] 기준 폴더 + 내가 넣은 값 을 그냥 이어 붙여서 파일을 엶
    // ⚠️ 핵심 취약점(경로 조작, Path Traversal):
    //    file=../../ 처럼 넣으면 resources 폴더 "밖"의 파일까지 열 수 있음
    java.io.FileInputStream fileInputStream = new java.io.FileInputStream(filepath + _file);

    int i;
    // [5] 파일을 1바이트씩 읽어서 (-1 = 파일 끝)
    while ((i = fileInputStream.read()) != -1) {
        // [6] 읽은 내용을 그대로 응답으로 보냄 → 파일 내용이 나에게 보임
        out.write(i);
    }
    // [7] 다 읽었으면 파일 닫기
    fileInputStream.close();

}catch(Exception e){
    // [8] 파일이 없거나 못 열면 404 "Not Found !"
    // → 경로가 틀렸는지 맞았는지 구분하는 신호로 쓸 수 있음
    response.sendError(404, "Not Found !" );
}
%>