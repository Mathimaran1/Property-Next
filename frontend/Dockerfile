FROM node:20-alpine

# Set working directory
WORKDIR /app

# Copy package files and install
COPY package.json package-lock.json* ./
RUN npm ci

# Copy application code
COPY . .

# Build the React application
RUN npm run build

# Expose the preview port
EXPOSE 4173

# Run the built app using vite preview
CMD ["npm", "run", "preview", "--", "--host", "0.0.0.0"]
