def qss():
    return """
    QWidget{
      background:#0f1220;
      color:#ffffff;
      font-family:Segoe UI;
      font-size:16px;
    }

    QLabel#Title{
      font-size:28px;
      font-weight:800;
      color:#6366f1;
    }

    QLabel#Muted{
      color:#9aa3b2;
    }

    QPushButton{
      background:#6366f1;
      border:none;
      padding:9px 14px;
      border-radius:10px;
      color:#ffffff;
      font-weight:700;
    }
    QPushButton:disabled{
      background:#3b3f68;
      color:#cbd5e1;
    }

    QPushButton#Secondary{
      background:transparent;
      border:1px solid #262a40;
      color:#cbd5e1;
    }
    QPushButton#Secondary:hover{
      border:1px solid #6366f1;
      color:#ffffff;
    }

    QLabel#StatusOk{
      background:rgba(52,211,153,0.12);
      color:#34d399;
      border:1px solid rgba(52,211,153,0.25);
      padding:10px;
      border-radius:10px;
    }

    QLabel#StatusErr{
      background:rgba(251,113,133,0.12);
      color:#fb7185;
      border:1px solid rgba(251,113,133,0.25);
      padding:10px;
      border-radius:10px;
    }

    QFrame#Card{
      background:#171a2b;
      border:1px solid #262a40;
      border-radius:14px;
    }

    QTableWidget{
      background:#111426;
      border:1px solid #262a40;
      border-radius:12px;
      gridline-color:#262a40;
      font-size:15px;
    }
    QTableWidget::item{
      padding:10px;
    }
    QHeaderView::section{
      background:#171a2b;
      color:#9aa3b2;
      padding:10px;
      border:none;
      font-weight:800;
      font-size:14px;
    }

    /* optional: even if the corner existed, keep it dark */
    QTableCornerButton::section{
      background:#171a2b;
      border:none;
    }
    """