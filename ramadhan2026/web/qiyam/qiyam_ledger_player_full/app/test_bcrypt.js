const bcrypt = require('bcryptjs');
const hash = '$2a$10$wRj8g8svN2Y9iYQ7M4QdY.9hJxulWEVJfA0uzMveGf9W3LfSCxL3q';
const pws = ['admin', 'password', 'qiyam', '123456', 'qiyam123', 'admin123'];
for (const pw of pws) {
  if (bcrypt.compareSync(pw, hash)) {
    console.log("FOUND PASSWORD: " + pw);
    process.exit(0);
  }
}
console.log("Not found in quick list");
