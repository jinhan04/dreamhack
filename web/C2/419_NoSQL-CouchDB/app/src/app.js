// [준비] 필요한 도구(라이브러리) 불러오기
var createError = require('http-errors');     // 404 같은 오류를 만들어 주는 도구
var express = require('express');             // 웹 서버 프레임워크 (파이썬의 Flask 같은 것)
var path = require('path');                   // 폴더/파일 경로를 다루는 도구
var cookieParser = require('cookie-parser');  // 요청의 쿠키를 읽어 주는 도구

// [DB 연결] CouchDB에 접속 (아이디·비번은 환경변수에 숨겨져 있음)
// nano = 자바스크립트에서 CouchDB를 쓰게 해 주는 도구
const nano = require('nano')(`http://${process.env.COUCHDB_USER}:${process.env.COUCHDB_PASSWORD}@couchdb:5984`);
// 'users'라는 DB(사용자 정보 저장소)를 쓰겠다
// ⭐ 나중에 users.get(X) 는 실제로 http://couchdb:5984/users/X 주소에 요청을 보냄
const users = nano.db.use('users');
var app = express();   // 웹 서버 만들기 (Flask의 app = Flask(__name__)과 같음)

// view engine setup
// [화면 설정] views 폴더의 .ejs 파일로 HTML 화면을 만든다
app.set('views', path.join(__dirname, 'views'));
app.set('view engine', 'ejs');

// [요청 해석 설정] 들어온 요청 본문을 req.body로 꺼낼 수 있게 해 줌
app.use(express.json());                            // JSON 본문 허용 → requests의 json= 으로 보낸 값
app.use(express.urlencoded({ extended: false }));   // 폼 본문 허용  → requests의 data= 로 보낸 값
app.use(cookieParser());                            // 쿠키 읽기 허용
app.use(express.static(path.join(__dirname, 'public')));  // public 폴더의 파일(그림, css 등)을 그대로 보여 줌

/* GET home page. */
// [1] 메인 페이지: GET / → index.ejs 화면을 보여 줌 (로그인 화면)
app.get('/', function(req, res, next) {
  res.render('index');
});

/* POST auth */
// [2] 로그인 검사: POST /auth  ← 🎯 이 문제의 핵심
app.post('/auth', function(req, res) {
    // [2-1] 내가 보낸 uid로 DB에서 문서 하나를 꺼냄
    //       ⚠️ uid를 아무 검사 없이 그대로 씀 → 주소 /users/{uid} 로 들어감
    users.get(req.body.uid, function(err, result) {
        // [2-2] 문서를 못 찾거나 오류가 나면 'error'
        if (err) {
            console.log(err);
            res.send('error');
            return;
        }
        // [2-3] 꺼낸 문서의 upw와 내가 보낸 upw가 "완전히 같으면" FLAG!
        //       ⚠️ 둘 다 '없는 값(undefined)'이면 어떻게 될까? 🤔
        if (result.upw === req.body.upw) {
            res.send(`FLAG: ${process.env.FLAG}`);
        } else {
            // [2-4] 다르면 'fail'
            res.send('fail');
        }
    });
});

// catch 404 and forward to error handler
// [3] 위에 없는 주소로 오면 404 오류를 만들어 넘김
app.use(function(req, res, next) {
  next(createError(404));
});

// error handler
// [4] 오류가 생기면 error.ejs 화면으로 보여 줌
app.use(function(err, req, res, next) {
  // set locals, only providing error in development
  res.locals.message = err.message;
  res.locals.error = req.app.get('env') === 'development' ? err : {};

  // render the error page
  res.status(err.status || 500);
  res.render('error');
});

// [5] 이 app을 다른 파일(서버 실행 파일)에서 쓸 수 있게 내보냄
module.exports = app;