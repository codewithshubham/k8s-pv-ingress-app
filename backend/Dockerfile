FROM node:18-alpine

WORKDIR /app

COPY package*.json ./

# Set npm proxy for corporate network
ENV HTTP_PROXY=http://web-proxy.corp.hpecorp.net:8080
ENV HTTPS_PROXY=http://web-proxy.corp.hpecorp.net:8080

RUN npm install

COPY . .

EXPOSE 3000

CMD ["npm", "start"]
