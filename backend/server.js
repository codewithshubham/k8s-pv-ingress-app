const express = require('express');
const mongoose = require('mongoose');
const cors = require('cors');

const app = express();
const PORT = process.env.PORT || 3000;

// MongoDB connection string (will come from environment variable)
const MONGO_URI = process.env.MONGO_URI || 'mongodb://localhost:27017/twotierdb';

// Middleware
app.use(cors());
app.use(express.json());

// MongoDB Schema for storing texts
const textSchema = new mongoose.Schema({
    text: {
        type: String,
        required: true
    },
    createdAt: {
        type: Date,
        default: Date.now
    }
});

const Text = mongoose.model('Text', textSchema);

// Connect to MongoDB
mongoose.connect(MONGO_URI)
    .then(() => console.log('Connected to MongoDB'))
    .catch(err => console.error('MongoDB connection error:', err));

// Health check endpoint
app.get('/api/health', (req, res) => {
    res.json({ status: 'healthy' });
});

// GET - Fetch all texts
app.get('/api/texts', async (req, res) => {
    try {
        const texts = await Text.find().sort({ createdAt: -1 });
        res.json(texts);
    } catch (error) {
        res.status(500).json({ error: error.message });
    }
});

// POST - Add new text
app.post('/api/texts', async (req, res) => {
    try {
        const { text } = req.body;
        
        if (!text) {
            return res.status(400).json({ error: 'Text is required' });
        }
        
        const newText = new Text({ text });
        await newText.save();
        
        res.status(201).json(newText);
    } catch (error) {
        res.status(500).json({ error: error.message });
    }
});

// Start server
app.listen(PORT, () => {
    console.log(`Backend server running on port ${PORT}`);
});
