const conf = {};
conf.useprotocol = 'http';

// Mobius 서버 설정
conf.cse = {
  host: '127.0.0.1',
  port: '7579',
  name: 'Mobius',
  id: '/Mobius2',
  mqttport: '1883'
};

// AE 및 도움 요청 컨테이너(cnt) 설정
conf.ae = {
  name: 'lab_help_ae',
  parent: '/Mobius',
  appid: 'ultrasonic_help',
  port: '9727'
};

conf.cnt = [
  { parent: '/Mobius/lab_help_ae', name: 'help_status' }
];

// TAS(nCube Thyme) TCP 포트
conf.tas = {
  host: '127.0.0.1',
  port: 3105
};

module.exports = conf;
