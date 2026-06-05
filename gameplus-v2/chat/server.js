import { createServer } from 'node:http';
import { Server } from 'socket.io';
import express from 'express';

const app = express();
const server = createServer(app);
const io = new Server(server, {
  cors: {
    origin: '*', // Permitem conexiuni de oriunde pentru test
  }
});

app.get('/', (req, res) => {
  res.send('Serverul de chat GamePlus rulează!');
});

io.on('connection', (socket) => {
  console.log('Un utilizator s-a conectat la chat');
  
  // Utilizatorul intră în camera specifică a meciului
  socket.on('joinMatch', (matchId) => {
    socket.join(`match_${matchId}`);
    console.log(`Utilizator intrat în camera meciului: match_${matchId}`);
  });

  // Când se primește un mesaj
  socket.on('sendMessage', (data) => {
    // Trimitem mesajul tuturor celor din acea cameră
    io.to(`match_${data.matchId}`).emit('newMessage', data);
  });

  socket.on('disconnect', () => {
    console.log('Un utilizator s-a deconectat');
  });
});

const PORT = 3000;
server.listen(PORT, () => {
  console.log(`Serverul de chat rulează pe http://localhost:${PORT}`);
});
