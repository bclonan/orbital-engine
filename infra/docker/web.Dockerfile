FROM node:22-alpine

ARG VITE_API_BASE=http://localhost:8000
ENV VITE_API_BASE=${VITE_API_BASE}

WORKDIR /app

COPY package.json /app/package.json
COPY apps/web/package.json /app/apps/web/package.json
RUN npm install

COPY apps/web /app/apps/web

RUN npm run build:web

EXPOSE 4173

CMD ["npm", "exec", "--workspace", "orbit-web", "vite", "preview", "--", "--host", "0.0.0.0", "--port", "4173"]
