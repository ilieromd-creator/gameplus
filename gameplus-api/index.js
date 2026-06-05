const express = require('express');
const cors = require('cors');
const app = express();
const port = 4000;

app.use(cors({ origin: '*' }));
app.use(express.json());

app.get('/api/ping', (req, res) => {
  res.json({ status: 'ok', message: 'GamePlus API is running!' });
});

app.post('/api/login', (req, res) => {
  const { email, password } = req.body;
  if (email && password) {
    res.json({ token: 'dummy-jwt-token-12345', user: { email, rank: 'Pro' } });
  } else {
    res.status(400).json({ error: 'Email and password required' });
  }
});

app.listen(port, () => {
  console.log(`Server listening on port ${port}`);
});
