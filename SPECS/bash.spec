Name:           bash
Version:        5.3
Release:        2%{?dist}
Summary:        The main Bash shell package, providing a command-line interface and script interpreter
Summary(ru):    Основной пакет оболочки Bash, предоставляющий командную строку и интерпретатор сценариев
License:        GPL-3.0-or-later
URL:            http://www.gnu.org/software/bash
Source0:        https://ftp.gnu.org/gnu/bash/%{name}-%{version}.tar.gz
#Source1:      niceos_colors.sh

Packager:       NICE SOFT GROUP LLC (ООО "НАЙС СОФТ ГРУПП") 5024245440 <niceos@ncsgp.ru>
Vendor:         NiceSOFT
Distribution:   NiceOS.Core
BugURL:         https://bugs.niceos.ru/
VCS:            https://specs.niceos.ru/rmps/%{name}

Provides:       /bin/bash
Provides:       /bin/sh
Provides:       bash-doc = %{version}

BuildRequires:  readline

Requires:       libacl
Requires:       readline
Requires(post): /bin/grep
Requires(post): /usr/bin/cp
Requires(postun): /bin/grep
Requires(postun): /usr/bin/mv

%description
Bash is a Unix shell and command language interpreter. It provides an interactive
command-line interface and a powerful scripting environment for automating
system tasks and program execution.

%description -l ru
Bash — это командная оболочка и интерпретатор языка команд. Она предоставляет
интерактивный интерфейс командной строки и мощные возможности сценариев для
автоматизации задач и выполнения программ.

%package        devel
Summary:        Development files for bash
Summary(ru):    Файлы разработки для bash
Requires:       %{name} = %{version}-%{release}

%description -n %{name}-devel
This subpackage contains development files for bash, such as headers and
auxiliary build metadata used when developing components related to bash.

%description -l ru -n %{name}-devel
Данный подпакет содержит файлы разработчика для bash, включая заголовочные файлы
и вспомогательные данные сборки, используемые при разработке компонентов,
связанных с bash.

%prep
%setup -q -n %{name}-%{version}

%build
%configure \
  --prefix=/usr             \
  --without-bash-malloc     \
  --with-installed-readline \
  --docdir=%{_docdir}/bash-%{version}

%make_build

%install
%make_install %{?_smp_mflags}
ln -sv bash %{buildroot}%{_bindir}/sh
install -vdm 755 %{buildroot}%{_sysconfdir}
install -vdm 755 %{buildroot}%{_sysconfdir}/profile.d
install -vdm 755 %{buildroot}%{_sysconfdir}/skel
rm %{buildroot}%{_libdir}/bash/Makefile.inc

cat > %{buildroot}%{_sysconfdir}/profile << "EOF"
# Built: ООО "НАЙС СОФТ ГРУПП" 5024245440 <niceos@ncsgp.ru>
# Начало /etc/profile
# Этот файл устанавливает общесистемные переменные окружения и запускает программы,
# которые применяются ко всем пользователям системы.

# Общесистемные алиасы и функции должны быть в /etc/bashrc. Личные переменные
# окружения и запускаемые программы пользователя помещаются в ~/.bash_profile.
# Личные алиасы и функции пользователя — в ~/.bashrc.

# Функции для управления путями. Второй аргумент — имя переменной пути, которую нужно изменить (по умолчанию: PATH)
pathremove () {
        local IFS=':'
        local NEWPATH
        local DIR
        local PATHVARIABLE=${2:-PATH}
        for DIR in ${!PATHVARIABLE} ; do
                if [ "$DIR" != "$1" ] ; then
                  NEWPATH=${NEWPATH:+$NEWPATH:}$DIR
                fi
        done
        export $PATHVARIABLE="$NEWPATH"
}

pathprepend () {
        pathremove $1 $2
        local PATHVARIABLE=${2:-PATH}
        export $PATHVARIABLE="$1${!PATHVARIABLE:+:${!PATHVARIABLE}}"
}

pathappend () {
        pathremove $1 $2
        local PATHVARIABLE=${2:-PATH}
        export $PATHVARIABLE="${!PATHVARIABLE:+${!PATHVARIABLE}:}$1"
}

export -f pathremove pathprepend pathappend

# Установка начального пути для поиска исполняемых файлов
export PATH=/usr/bin

if [ ! -L /bin ]; then
        pathappend /bin
fi

if [ $EUID -eq 0 ] ; then
        pathappend /usr/sbin
        if [ ! -L /sbin ]; then
                pathappend /sbin
        fi
        #unset HISTFILE
fi

# Установка переменных окружения для истории команд
# Путь к истории
export HISTFILE="$HOME/.bash_history"

# Размер истории
export HISTSIZE=10000
export HISTFILESIZE=50000

# Управление дубликатами и игнором команд
export HISTCONTROL=ignoredups:erasedups:ignorespace
export HISTIGNORE="&:[bf]g:exit:ls:cd:pwd:clear"

# Формат с датой/временем
export HISTTIMEFORMAT="%F %T "

# Права доступа к истории
export HISTFILEMODE=600

# Сохранять и синхронизировать историю между сессиями
shopt -s histappend
shopt -s cmdhist lithist
export PROMPT_COMMAND="history -a; history -c; history -r; $PROMPT_COMMAND"


# Установка путей по умолчанию для графических систем
export XDG_DATA_DIRS=${XDG_DATA_DIRS:-$HOME/.local/share/flatpak/exports/share:/var/lib/flatpak/exports/share:/usr/local/share:/usr/share}
export XDG_CONFIG_DIRS=${XDG_CONFIG_DIRS:-/etc/xdg}
if [ -z "${XDG_RUNTIME_DIR:-}" ] && [ -d "/run/user/$UID" ]; then
  export XDG_RUNTIME_DIR="/run/user/$UID"
fi

# Настройка приглашения командной строки: красное для root, зеленое для пользователей
NORMAL="\[\e[0m\]"
RED="\[\e[1;31m\]"
GREEN="\[\e[1;32m\]"
if [[ $EUID == 0 ]] ; then
  PS1="$RED\u@\h [ $NORMAL\w$RED ]# $NORMAL"
else
  PS1="$GREEN\u@\h [ $NORMAL\w$GREEN ]\$ $NORMAL"
fi

for script in /etc/profile.d/*.sh ; do
        if [ -r $script ] ; then
                . $script
        fi
done

unset script RED GREEN NORMAL

export EDITOR=vim
export VISUAL=vim
export PAGER=less

# Конец /etc/profile
EOF

# Create dircolors
cat > %{buildroot}%{_sysconfdir}/profile.d/dircolors.sh << "EOF"
# Built: ООО "НАЙС СОФТ ГРУПП" 5024245440 <niceos@ncsgp.ru>
# Этот файл настраивает поддержку цветного вывода для команд ls и grep.
# Алиасы для этих команд задаются здесь и в /etc/bashrc.

if [ -f "/etc/dircolors" ]; then
  eval "$(dircolors -b "/etc/dircolors")"
  if [ -f "$HOME/.dircolors" ]; then
    eval $(dircolors -b $HOME/.dircolors)
  fi
fi
alias ls='ls --color=auto'
grep --help | grep color >/dev/null 2>&1
if [ $? -eq 0 ]; then
  alias grep='grep --color=auto'
fi
EOF

cat > %{buildroot}%{_sysconfdir}/profile.d/extrapaths.sh << "EOF"
# Built: ООО "НАЙС СОФТ ГРУПП" 5024245440 <niceos@ncsgp.ru>
# Этот файл добавляет дополнительные пути для поиска пакетов и исполняемых файлов.

if [ -d /usr/local/lib/pkgconfig ] ; then
        pathappend /usr/local/lib/pkgconfig PKG_CONFIG_PATH
fi
if [ -d /usr/local/bin ]; then
        pathprepend /usr/local/bin
fi
if [ -d "/usr/local/sbin" ] && [ "$(id -u)" -eq 0 ]; then
        pathprepend /usr/local/sbin
fi
if [ -d /usr/local/share ]; then
        pathprepend /usr/local/share XDG_DATA_DIRS
fi
pathappend /usr/share/info INFOPATH

whichall() {
    # Выводит все найденные пути для указанной команды
    type -a "$1"
}
EOF

cat > %{buildroot}%{_sysconfdir}/profile.d/readline.sh << "EOF"
# Built: ООО "НАЙС СОФТ ГРУПП" 5024245440 <niceos@ncsgp.ru>
# Этот файл настраивает переменную INPUTRC для управления поведением ввода в терминале.

if [ -z "$INPUTRC" ] && [ ! -f "$HOME/.inputrc" ]; then
    INPUTRC="/etc/inputrc"
fi

export INPUTRC
EOF

cat > %{buildroot}%{_sysconfdir}/profile.d/umask.sh << "EOF"
# Built: ООО "НАЙС СОФТ ГРУПП" 5024245440 <niceos@ncsgp.ru>
# Этот файл задает umask по умолчанию для новых файлов и директорий.
# umask 002: файлы — 664 (rw-rw-r--), директории — 775 (rwxrwxr-x)
# umask 022: файлы — 644 (rw-r--r--), директории — 755 (rwxr-xr-x)

if [ "$(id -gn)" = "$(id -un)" -a $EUID -gt 99 ] ; then
  umask 002
else
  umask 022
fi
EOF

cat > %{buildroot}%{_sysconfdir}/profile.d/i18n.sh << "EOF"
# Built: ООО "НАЙС СОФТ ГРУПП" 5024245440 <niceos@ncsgp.ru>
# Этот файл управляет настройками локализации системы.

unset LANG LC_CTYPE LC_NUMERIC LC_TIME LC_COLLATE LC_MONETARY LC_MESSAGES \
      LC_PAPER LC_NAME LC_ADDRESS LC_TELEPHONE LC_MEASUREMENT LC_IDENTIFICATION

if [ -n "$XDG_CONFIG_HOME" ] && [ -r "$XDG_CONFIG_HOME/locale.conf" ]; then
  . "$XDG_CONFIG_HOME/locale.conf"
elif [ -r /etc/locale.conf ]; then
  . /etc/locale.conf
fi

export LANG="${LANG:-C}"
[ -n "$LC_CTYPE" ]          && export LC_CTYPE
[ -n "$LC_NUMERIC" ]        && export LC_NUMERIC
[ -n "$LC_TIME" ]           && export LC_TIME
[ -n "$LC_COLLATE" ]        && export LC_COLLATE
[ -n "$LC_MONETARY" ]       && export LC_MONETARY
[ -n "$LC_MESSAGES" ]       && export LC_MESSAGES
[ -n "$LC_PAPER" ]          && export LC_PAPER
[ -n "$LC_NAME" ]           && export LC_NAME
[ -n "$LC_ADDRESS" ]        && export LC_ADDRESS
[ -n "$LC_TELEPHONE" ]      && export LC_TELEPHONE
[ -n "$LC_MEASUREMENT" ]    && export LC_MEASUREMENT
[ -n "$LC_IDENTIFICATION" ] && export LC_IDENTIFICATION
EOF

cat > %{buildroot}%{_sysconfdir}/bashrc << "EOF"
# Built: ООО "НАЙС СОФТ ГРУПП" 5024245440 <niceos@ncsgp.ru>
# Этот файл содержит общесистемные алиасы и функции для всех пользователей.

# Общесистемные переменные окружения и программы — в /etc/profile.
# Личные переменные и программы — в ~/.bash_profile. Личные алиасы и функции — в ~/.bashrc.

alias ls='ls --color=auto'
alias ll='ls -l'
alias la='ls -a'
alias diff='diff --color=auto'
alias grep='grep --color=auto'
alias home='cd ~'
alias rm='rm -i'

NORMAL="\[\e[0m\]"
RED="\[\e[1;31m\]"
GREEN="\[\e[1;32m\]"
if [ "$(id -u)" -eq 0 ]; then
  PS1="$RED\u@\h [ $NORMAL\w$RED ]# $NORMAL"
else
  PS1="$GREEN\u@\h [ $NORMAL\w$GREEN ]\$ $NORMAL"
fi

unset RED GREEN NORMAL

l() {
    # Выводит детальный список файлов с цветным форматированием
    ls -alhs --color=auto "$@"
}

ipinfo() {
    # Цветовые коды для оформления вывода (согласованы с sysinfo)
    local CYAN="\033[1;36m"
    local RESET="\033[0m"

    # Локальные IP-адреса, исключая Docker и виртуальные интерфейсы
    echo -e "${CYAN}Локальные IP:${RESET}"
    # Фильтруем интерфейсы: исключаем lo, docker0, br-*, veth*
    local interfaces=$(ip link show | grep '^[0-9]' | grep -v 'lo\|docker0\|br-\|veth' | awk -F': ' '{print $2}')
    if [ -n "$interfaces" ]; then
        for iface in $interfaces; do
            local ip_addr=$(ip addr show "$iface" 2>/dev/null | grep -w inet | awk '{print $2}' | cut -d'/' -f1)
            local ip6_addr=$(ip addr show "$iface" 2>/dev/null | grep -w inet6 | awk '{print $2}' | cut -d'/' -f1 | grep -v '^fe80')
            local mac_addr=$(ip link show "$iface" 2>/dev/null | awk '/ether/ {print $2}')
            local status=$(ip link show "$iface" 2>/dev/null | awk '/state/ {print $9}')
            echo -e "  Интерфейс: $iface"
            [ -n "$ip_addr" ] && echo -e "    IPv4: $ip_addr" || echo -e "    IPv4: не назначен"
            [ -n "$ip6_addr" ] && echo -e "    IPv6: $ip6_addr" || echo -e "    IPv6: не назначен"
            [ -n "$mac_addr" ] && echo -e "    MAC: $mac_addr"
            [ -n "$status" ] && echo -e "    Статус: $status"
        done
    else
        echo -e "  Нет физических сетевых интерфейсов"
    fi

    # Внешний IP через ifconfig.me
    echo -e "${CYAN}Внешний IP:${RESET}"
    local ext_ip=$(curl -s --connect-timeout 3 ifconfig.me 2>/dev/null)
    if [ -n "$ext_ip" ] && [[ "$ext_ip" =~ ^[0-9]+\.[0-9]+\.[0-9]+\.[0-9]+$ ]]; then
        echo -e "  $ext_ip (через ifconfig.me)"
    else
        echo -e "  N/A (не удалось определить, проверьте подключение к интернету)"
    fi

    # DNS-серверы через systemd-resolved или /etc/resolv.conf
    echo -e "${CYAN}DNS-серверы:${RESET}"
    if command -v systemd-resolve >/dev/null 2>&1; then
        local dns_servers=$(systemd-resolve --status 2>/dev/null | grep 'DNS Servers' | awk '{print $3}' | tr '\n' ' ')
        if [ -n "$dns_servers" ]; then
            echo -e "  $dns_servers (через systemd-resolved)"
        else
            echo -e "  Не удалось получить через systemd-resolved, проверяем /etc/resolv.conf"
            local dns_servers_fallback=$(cat /etc/resolv.conf 2>/dev/null | grep '^nameserver' | awk '{print $2}' | tr '\n' ' ')
            [ -n "$dns_servers_fallback" ] && echo -e "  $dns_servers_fallback (через /etc/resolv.conf)" || echo -e "  Не заданы"
        fi
    else
        local dns_servers=$(cat /etc/resolv.conf 2>/dev/null | grep '^nameserver' | awk '{print $2}' | tr '\n' ' ')
        [ -n "$dns_servers" ] && echo -e "  $dns_servers (через /etc/resolv.conf)" || echo -e "  Не заданы"
    fi
}

sysinfo() {
    # Цветовые коды для оформления вывода
    local CYAN="\033[1;36m"
    local RESET="\033[0m"

    # Сбор информации о системе
    echo -e "${CYAN}Система:${RESET} $(uname -srvmo)"

    # Память (добавлено свободное место)
    local mem_info=$(free -h | grep Mem | awk '{print $2 " всего, " $3 " использовано, " $4 " свободно"}')
    echo -e "${CYAN}Память:${RESET} $mem_info"

    # Процессор (добавлено количество ядер и текущая частота)
    local cpu_model=$(LANG=C lscpu | grep 'Model name' | sed 's/Model name:\s*//' | tr -s ' ')
    local cpu_cores=$(nproc)
    local cpu_freq=$(cat /proc/cpuinfo | grep 'cpu MHz' | head -1 | awk '{print $4 " MHz"}')
    echo -e "${CYAN}Процессор:${RESET} $cpu_model (Ядер: $cpu_cores, $cpu_freq)"

    # Uptime (форматированный вывод)
    echo -e "${CYAN}Uptime:${RESET} $(uptime -p | sed 's/up //')"

    # Диск (общее и доступное место на корневом разделе)
    local disk_info=$(df -h / | tail -1 | awk '{print $2 " всего, " $3 " использовано, " $4 " доступно"}')
    echo -e "${CYAN}Диск (/):${RESET} $disk_info"

    # Проверка виртуализации
    local virt_type=""
    if command -v systemd-detect-virt >/dev/null 2>&1; then
        virt_type=$(systemd-detect-virt)
        if [ "$virt_type" = "none" ]; then
            echo -e "${CYAN}Виртуализация:${RESET} Физическая система"
        else
            echo -e "${CYAN}Виртуализация:${RESET} $virt_type"
            # Дополнительная информация о гипервизоре
            if [ -f /sys/hypervisor/type ]; then
                local hypervisor=$(cat /sys/hypervisor/type)
                echo -e "${CYAN}Гипервизор:${RESET} $hypervisor"
            fi
        fi
    else
        echo -e "${CYAN}Виртуализация:${RESET} Не удалось определить (требуется systemd-detect-virt)"
    fi

    # Сетевая информация (основной интерфейс и IP)
    local net_iface=$(ip link show | grep '^[0-9]' | grep -v 'lo' | awk -F': ' '{print $2}' | head -1)
    if [ -n "$net_iface" ]; then
        local ip_addr=$(ip addr show "$net_iface" 2>/dev/null | grep -w inet | awk '{print $2}' | cut -d'/' -f1)
        if [ -n "$ip_addr" ]; then
            echo -e "${CYAN}Сеть:${RESET} $net_iface ($ip_addr)"
        else
            echo -e "${CYAN}Сеть:${RESET} $net_iface (IP не назначен)"
        fi
    else
        echo -e "${CYAN}Сеть:${RESET} Нет активных сетевых интерфейсов"
    fi

    # Нагрузка системы
    local load_avg=$(uptime | awk -F'load average:' '{print $2}' | tr -d ',')
    echo -e "${CYAN}Нагрузка:${RESET} $load_avg"

    # Версия ядра и дистрибутив
    local distro=$(cat /etc/*release | grep -w PRETTY_NAME | cut -d'"' -f2)
    [ -n "$distro" ] && echo -e "${CYAN}Дистрибутив:${RESET} $distro"
}

# Обёртка для tdnf в интерактивных сессиях
if [[ $- == *i* ]]; then
    tdnf() {
        command tdnf "$@"
        local ret=$?

        if [[ "$1" == "remove" ]]; then
            hash -r
        fi

        return $ret
    }
fi
EOF

cat > %{buildroot}%{_sysconfdir}/skel/.bash_profile << "EOF"
# Built: ООО "НАЙС СОФТ ГРУПП" 5024245440 <niceos@ncsgp.ru>
# Этот файл содержит личные переменные окружения и программы для нового пользователя.

# Личные алиасы и функции — в ~/.bashrc. Общесистемные настройки — в /etc/profile и /etc/bashrc.

if [ -f "$HOME/.bashrc" ]; then
  source $HOME/.bashrc
fi

if [ -d "$HOME/bin" ]; then
  pathprepend $HOME/bin
fi

if [ -f "$HOME/.ssh-agent" ]; then
  eval "$(ssh-agent)"
fi
EOF

cat > %{buildroot}%{_sysconfdir}/skel/.bashrc << "EOF"
# Built: ООО "НАЙС СОФТ ГРУПП" 5024245440 <niceos@ncsgp.ru>
# Этот файл предназначен для личных алиасов и функций пользователя.

# Личные переменные и программы — в ~/.bash_profile. Общесистемные настройки — в /etc/profile и /etc/bashrc.

if [ -f "%{_sysconfdir}/bashrc" ]; then
  source /etc/bashrc
fi

if command -v fzf >/dev/null 2>&1; then
    eval "$(fzf --bash)"
fi

export LANG=ru_RU.UTF-8

EOF

cat > %{buildroot}%{_sysconfdir}/skel/.bash_logout << "EOF"
# Built: ООО "НАЙС СОФТ ГРУПП" 5024245440 <niceos@ncsgp.ru>
# Этот файл выполняет действия при выходе пользователя из системы.
clear
EOF

cat > %{buildroot}%{_sysconfdir}/skel/.profile << "EOF"
# Built: ООО "НАЙС СОФТ ГРУПП" 5024245440 <niceos@ncsgp.ru>
# Этот файл задает личные переменные окружения и программы для пользователя.

if [ -d "$HOME/bin" ] ; then
  pathprepend $HOME/bin
fi

export LANG=ru_RU.UTF-8
EOF

#install -D -m 0755 %{SOURCE1} %{buildroot}%{_sysconfdir}/profile.d/niceos_colors.sh

dircolors -p > %{buildroot}%{_sysconfdir}/dircolors

rm -rf %{buildroot}%{_infodir}

%if 0%{?with_check}
%check
make NON_ROOT_USERNAME=nobody %{?_smp_mflags} check
%endif

%post
if [ $1 -eq 1 ]; then
  if [ ! -f "/root/.bash_logout" ]; then
    cp %{_sysconfdir}/skel/.bash_logout /root/.bash_logout
  fi
  if [ ! -f "/root/.bashrc" ]; then
    cp %{_sysconfdir}/skel/.bashrc /root/.bashrc
  fi
  if [ ! -f "/root/.profile" ]; then
    cp %{_sysconfdir}/skel/.profile /root/.profile
  fi
  if [ ! -f "/root/.bash_profile" ]; then
    cp %{_sysconfdir}/skel/.bash_profile /root/.bash_profile
  fi

  if [ ! -f %{_sysconfdir}/shells ]; then
    echo "/bin/sh" >> %{_sysconfdir}/shells
    echo "/bin/bash" >> %{_sysconfdir}/shells
    echo "%{_bindir}/sh" >> %{_sysconfdir}/shells
    echo "%{_bindir}/bash" >> %{_sysconfdir}/shells
  else
    grep -q '^/bin/sh$' %{_sysconfdir}/shells || \
        echo "/bin/sh" >> %{_sysconfdir}/shells
    grep -q '^/bin/bash$' %{_sysconfdir}/shells || \
        echo "/bin/bash" >> %{_sysconfdir}/shells
    grep -q '^%{_bindir}/sh$' %{_sysconfdir}/shells || \
        echo "%{_bindir}/sh" >> %{_sysconfdir}/shells
    grep -q '^%{_bindir}/bash$' %{_sysconfdir}/shells || \
        echo "%{_bindir}/bash" >> %{_sysconfdir}/shells
  fi
fi

%postun
if [ $1 -eq 0 ]; then
  if [ -f "/root/.bash_logout" ]; then
    rm -f /root/.bash_logout
  fi
  if [ ! -x /bin/sh ]; then
    grep -v '^/bin/sh$'  %{_sysconfdir}/shells | \
        grep -v '^/bin/sh$' > %{_sysconfdir}/shells.rpm && \
        mv %{_sysconfdir}/shells.rpm %{_sysconfdir}/shells
  fi
  if [ ! -x /bin/bash ]; then
    grep -v '^/bin/bash$'  %{_sysconfdir}/shells | \
        grep -v '^/bin/bash$' > %{_sysconfdir}/shells.rpm && \
        mv %{_sysconfdir}/shells.rpm %{_sysconfdir}/shells
  fi
  if [ ! -x %{_bindir}/sh ]; then
    grep -v '^%{_bindir}/sh$'  %{_sysconfdir}/shells | \
        grep -v '^%{_bindir}/sh$' > %{_sysconfdir}/shells.rpm && \
        mv %{_sysconfdir}/shells.rpm %{_sysconfdir}/shells
  fi
  if [ ! -x %{_bindir}/bash ]; then
    grep -v '^%{_bindir}/bash$'  %{_sysconfdir}/shells | \
        grep -v '^%{_bindir}/bash$' > %{_sysconfdir}/shells.rpm && \
        mv %{_sysconfdir}/shells.rpm %{_sysconfdir}/shells
  fi
fi

%files
%defattr(-,root,root)
%{_bindir}/*
%{_libdir}/%{name}/*
%{_mandir}/*/*

%config(noreplace) %{_sysconfdir}/bashrc
%config(noreplace) %{_sysconfdir}/profile
%config(noreplace) %{_sysconfdir}/dircolors
%ghost %config(noreplace) %{_sysconfdir}/shells
%config(noreplace) %{_sysconfdir}/profile.d/*.sh
%config(noreplace) %{_sysconfdir}/skel/.bash_profile
%config(noreplace) %{_sysconfdir}/skel/.bashrc
%config(noreplace) %{_sysconfdir}/skel/.bash_logout
%config(noreplace) %{_sysconfdir}/skel/.profile

%{_docdir}/%{name}-%{version}/*
%{_datadir}/locale/*/LC_MESSAGES/*

%files devel
%defattr(-,root,root)
%{_includedir}/%{name}/*
%{_libdir}/pkgconfig/*

%changelog
* Mon Mar 02 2026 NiceOS Team <niceos@ncsgp.ru> - 5.3-2
- XDG_RUNTIME_DIR fixes
* Wed Jan 07 2026 NiceOS Team <niceos@ncsgp.ru> - 5.3-1
- Initial build for NiceOS (Первая сборка для НАЙС.ОС)
