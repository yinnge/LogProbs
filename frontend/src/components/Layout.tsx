import { Layout as AntLayout, Typography, Menu } from 'antd'
import { ReactNode } from 'react'
import { useNavigate, useLocation } from 'react-router-dom'
import { HomeOutlined, PlusOutlined, DollarOutlined } from '@ant-design/icons'

const { Header, Content, Footer } = AntLayout
const { Title } = Typography

interface LayoutProps {
  children: ReactNode
}

const Layout = ({ children }: LayoutProps) => {
  const navigate = useNavigate()
  const location = useLocation()

  const menuItems = [
    {
      key: '/',
      icon: <HomeOutlined />,
      label: '指纹列表',
    },
    {
      key: '/add',
      icon: <PlusOutlined />,
      label: '新增指纹',
    },
    {
      key: '/pricing',
      icon: <DollarOutlined />,
      label: '价格管理',
    },
  ]

  const getSelectedKey = () => {
    if (location.pathname.startsWith('/verify')) return '/'
    return location.pathname
  }

  return (
    <AntLayout style={{ minHeight: '100vh' }}>
      <Header style={{ background: '#001529', display: 'flex', alignItems: 'center', padding: '0 24px' }}>
        <Title level={3} style={{ color: 'white', margin: 0, marginRight: 48, whiteSpace: 'nowrap' }}>
          LLM 模型指纹管理系统
        </Title>
        <Menu
          theme="dark"
          mode="horizontal"
          selectedKeys={[getSelectedKey()]}
          items={menuItems}
          onClick={({ key }) => navigate(key)}
          style={{ flex: 1, minWidth: 0 }}
        />
      </Header>

      <Content style={{ padding: '24px 50px', background: '#f0f2f5' }}>
        <div style={{ background: '#fff', padding: 24, minHeight: 'calc(100vh - 134px)' }}>
          {children}
        </div>
      </Content>

      <Footer style={{ textAlign: 'center', background: '#f0f2f5' }}>
        LLM Model Fingerprint Management System ©2026
      </Footer>
    </AntLayout>
  )
}

export default Layout
