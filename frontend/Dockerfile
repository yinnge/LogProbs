# 构建阶段 - 使用官方镜像（请先配置 Docker 镜像加速器）
FROM node:18-alpine AS builder

WORKDIR /app

# 复制依赖文件
COPY package*.json ./

# 使用淘宝 npm 镜像源加速依赖安装
RUN npm config set registry https://registry.npmmirror.com && npm install

# 复制源代码
COPY . .

# 构建应用
ARG VITE_API_URL=http://localhost/api
ENV VITE_API_URL=${VITE_API_URL}

RUN npm run build

# 生产阶段 - 使用官方镜像
FROM nginx:1.25-alpine

# 复制构建产物
COPY --from=builder /app/dist /usr/share/nginx/html

# 复制 Nginx 配置
COPY nginx.conf /etc/nginx/conf.d/default.conf

# 暴露端口
EXPOSE 80

CMD ["nginx", "-g", "daemon off;"]
