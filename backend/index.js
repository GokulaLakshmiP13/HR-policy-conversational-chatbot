import express from 'express';
import cors from 'cors';
import dotenv from 'dotenv';
import authRoutes from './src/routes/authRoutes.js';

dotenv.config();

const app = express();
const PORT = process.env.PORT || 5000;

// Middleware
app.use(cors({
  origin: true, // Allow any origin for development
  credentials: true
}));
app.use(express.json());

// Routes
app.use('/api/auth/otp', authRoutes);

// Health Check
app.get('/', (req, res) => {
  res.send('HR Chatbot Backend is running on Port 5000');
});

// Start Server
app.listen(PORT, () => {
  console.log(`Server running on port ${PORT}`);
});
