# 使用官方镜像（请先配置 Docker 镜像加速器）
FROM nginx:1.25-alpine

# 复制自定义配置文件
COPY nginx.conf /etc/nginx/nginx.conf

# 暴露端口
EXPOSE 80

# 启动 Nginx
CMD ["nginx", "-g", "daemon off;"]
