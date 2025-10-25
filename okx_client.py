"""
OKX API客户端 - 用于AI代理操控交易账户
支持现货和合约交易的完整API封装
"""

import hmac
import hashlib
import base64
import time
import requests
import logging
from typing import Dict, List, Optional, Any
from datetime import datetime
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry


class OKXClient:
    """OKX API客户端，供AI代理使用"""

    BASE_URL = "https://www.okx.com"
    
    def __init__(self, api_key: str, api_secret: str, passphrase: str, testnet: bool = False):
        """
        初始化OKX客户端
        
        Args:
            api_key: OKX API密钥
            api_secret: OKX API密钥对应的Secret
            passphrase: OKX API密钥对应的Passphrase
            testnet: 是否使用模拟交易（默认：否）
        """
        self.api_key = api_key
        self.api_secret = api_secret
        self.passphrase = passphrase
        self.testnet = testnet
        self.logger = logging.getLogger(__name__)
        
        if testnet:
            self.BASE_URL = "https://www.okx.com"  # OKX使用同一个域名，通过simulated参数区分
        
        # 创建带重试机制的session
        self.session = self._create_session()
    
    def _create_session(self) -> requests.Session:
        """
        创建带重试机制的requests session
        
        自动重试策略:
        - SSL错误: 重试3次
        - 连接错误: 重试3次
        - 指数退避: 0.5s, 1s, 2s
        """
        session = requests.Session()
        
        # 配置重试策略
        retry_strategy = Retry(
            total=3,
            backoff_factor=0.5,
            status_forcelist=[429, 500, 502, 503, 504],
            allowed_methods=["GET", "POST", "DELETE"],
            raise_on_status=False
        )
        
        adapter = HTTPAdapter(
            max_retries=retry_strategy,
            pool_connections=10,
            pool_maxsize=10
        )
        
        session.mount("https://", adapter)
        session.mount("http://", adapter)
        
        return session
    
    def _generate_signature(self, timestamp: str, method: str, request_path: str, body: str = '') -> str:
        """
        生成OKX API签名
        
        签名规则: Base64(HMAC-SHA256(timestamp + method + requestPath + body, secretKey))
        """
        message = timestamp + method + request_path + body
        mac = hmac.new(
            self.api_secret.encode('utf-8'),
            message.encode('utf-8'),
            hashlib.sha256
        )
        signature = base64.b64encode(mac.digest()).decode('utf-8')
        return signature
    
    def _request(self, method: str, endpoint: str, params: Dict = None, 
                 body: Dict = None, signed: bool = False) -> Dict:
        """
        向OKX API发送HTTP请求
        
        Args:
            method: HTTP方法 (GET, POST, DELETE)
            endpoint: API端点
            params: URL参数
            body: 请求体（POST）
            signed: 是否需要签名
            
        Returns:
            API响应字典
        """
        if params is None:
            params = {}
        
        url = f"{self.BASE_URL}{endpoint}"
        
        # 构建请求路径（用于签名）
        request_path = endpoint
        if params:
            query_string = '&'.join([f"{k}={v}" for k, v in params.items()])
            request_path = f"{endpoint}?{query_string}"
        
        headers = {
            'Content-Type': 'application/json'
        }
        
        body_str = ''
        if body:
            import json
            body_str = json.dumps(body)
        
        if signed:
            timestamp = datetime.utcnow().isoformat(timespec='milliseconds') + 'Z'
            signature = self._generate_signature(timestamp, method, request_path, body_str)
            
            headers.update({
                'OK-ACCESS-KEY': self.api_key,
                'OK-ACCESS-SIGN': signature,
                'OK-ACCESS-TIMESTAMP': timestamp,
                'OK-ACCESS-PASSPHRASE': self.passphrase
            })
            
            if self.testnet:
                headers['x-simulated-trading'] = '1'
        
        # 尝试发送请求
        max_attempts = 3
        last_error = None
        
        for attempt in range(1, max_attempts + 1):
            try:
                if method == 'GET':
                    response = self.session.get(url, params=params, headers=headers, timeout=30)
                elif method == 'POST':
                    response = self.session.post(url, params=params, data=body_str, headers=headers, timeout=30)
                elif method == 'DELETE':
                    response = self.session.delete(url, params=params, headers=headers, timeout=30)
                else:
                    raise ValueError(f"不支持的HTTP方法: {method}")
                
                response.raise_for_status()
                result = response.json()
                
                # OKX API 返回格式: {"code": "0", "msg": "", "data": [...]}
                if result.get('code') != '0':
                    error_msg = result.get('msg', 'Unknown error')
                    raise Exception(f"OKX API错误: {error_msg}")
                
                return result
                
            except requests.exceptions.SSLError as e:
                last_error = e
                if attempt < max_attempts:
                    self.logger.warning(f"[RETRY {attempt}/{max_attempts}] SSL错误: {str(e)[:100]}")
                    time.sleep(1 * attempt)
                    continue
                    
            except requests.exceptions.ConnectionError as e:
                last_error = e
                if attempt < max_attempts:
                    self.logger.warning(f"[RETRY {attempt}/{max_attempts}] 连接错误: {str(e)[:100]}")
                    time.sleep(1 * attempt)
                    continue
                    
            except requests.exceptions.Timeout as e:
                last_error = e
                if attempt < max_attempts:
                    self.logger.warning(f"[RETRY {attempt}/{max_attempts}] 超时错误: {str(e)[:100]}")
                    time.sleep(1 * attempt)
                    continue
                    
            except requests.exceptions.HTTPError as e:
                error_msg = f"API请求失败: {str(e)}"
                try:
                    error_detail = response.json()
                    error_msg += f" | 详细信息: {error_detail}"
                except:
                    pass
                raise Exception(error_msg)
                
            except Exception as e:
                last_error = e
                self.logger.error(f"未知错误: {type(e).__name__} - {str(e)}")
                raise Exception(f"API请求失败: {str(e)}")
        
        # 所有重试都失败
        error_msg = f"API请求失败（{max_attempts}次重试后）: {type(last_error).__name__} - {str(last_error)}"
        self.logger.error(error_msg)
        raise Exception(error_msg)
    
    # ========== 账户信息接口 ==========
    
    def get_account_balance(self, ccy: str = None) -> Dict:
        """
        获取账户资产余额
        
        Args:
            ccy: 币种（可选，如'USDT'），不填则返回所有币种
        """
        params = {}
        if ccy:
            params['ccy'] = ccy
        return self._request('GET', '/api/v5/account/balance', params=params, signed=True)
    
    def get_futures_usdt_balance(self) -> float:
        """获取合约账户USDT总余额"""
        result = self.get_account_balance(ccy='USDT')
        if result['code'] == '0' and result['data']:
            details = result['data'][0].get('details', [])
            for detail in details:
                if detail['ccy'] == 'USDT':
                    # 总权益 = 可用余额 + 冻结余额 + 未实现盈亏
                    return float(detail.get('eq', 0))
        return 0.0
    
    def get_futures_available_balance(self) -> float:
        """获取合约账户可用余额"""
        result = self.get_account_balance(ccy='USDT')
        if result['code'] == '0' and result['data']:
            details = result['data'][0].get('details', [])
            for detail in details:
                if detail['ccy'] == 'USDT':
                    return float(detail.get('availBal', 0))
        return 0.0
    
    def get_account_config(self) -> Dict:
        """获取账户配置"""
        return self._request('GET', '/api/v5/account/config', signed=True)
    
    def get_futures_positions(self, inst_type: str = 'SWAP') -> List[Dict]:
        """
        获取所有持仓
        
        Args:
            inst_type: 产品类型 SWAP（永续合约）/ FUTURES（交割合约）
        """
        params = {'instType': inst_type}
        result = self._request('GET', '/api/v5/account/positions', params=params, signed=True)
        return result.get('data', [])
    
    def get_active_positions(self) -> List[Dict]:
        """获取活跃持仓（非零仓位）"""
        positions = self.get_futures_positions()
        return [p for p in positions if float(p.get('pos', 0)) != 0]
    
    def get_positions(self) -> List[Dict]:
        """兼容性方法 - 获取持仓"""
        return self.get_futures_positions()
    
    # ========== 市场数据接口 ==========
    
    def get_ticker_price(self, symbol: str = None) -> Dict:
        """
        获取最新价格
        
        Args:
            symbol: 交易对（如'BTC-USDT-SWAP'）
        """
        params = {}
        if symbol:
            params['instId'] = symbol
        result = self._request('GET', '/api/v5/market/ticker', params=params)
        if result['code'] == '0' and result['data']:
            return {'price': result['data'][0]['last']}
        return {'price': '0'}
    
    def get_futures_24h_ticker(self, symbol: str) -> Dict:
        """
        获取24小时价格统计
        
        Args:
            symbol: 交易对（如'BTC-USDT-SWAP'）
        """
        params = {'instId': symbol}
        result = self._request('GET', '/api/v5/market/ticker', params=params)
        if result['code'] == '0' and result['data']:
            ticker = result['data'][0]
            return {
                'lastPrice': ticker.get('last', '0'),
                'priceChangePercent': ticker.get('changePercent', '0'),
                'highPrice': ticker.get('high24h', '0'),
                'lowPrice': ticker.get('low24h', '0'),
                'volume': ticker.get('vol24h', '0'),
                'quoteVolume': ticker.get('volCcy24h', '0')
            }
        return {}
    
    def get_order_book(self, symbol: str, limit: int = 100) -> Dict:
        """
        获取订单簿深度
        
        Args:
            symbol: 交易对（如'BTC-USDT-SWAP'）
            limit: 深度档位（最大400）
            
        Returns:
            {'bids': [[price, volume], ...], 'asks': [[price, volume], ...]}
        """
        params = {
            'instId': symbol,
            'sz': min(limit, 400)  # OKX最大支持400档
        }
        result = self._request('GET', '/api/v5/market/books', params=params)
        
        if result['code'] == '0' and result['data']:
            book = result['data'][0]
            # OKX返回的格式：[price, volume, liquidatedOrders, ordersNum]
            # 我们只需要前两个字段
            return {
                'bids': [[bid[0], bid[1]] for bid in book.get('bids', [])],
                'asks': [[ask[0], ask[1]] for ask in book.get('asks', [])]
            }
        return {'bids': [], 'asks': []}
    
    def get_klines(self, symbol: str, interval: str, limit: int = 100,
                   startTime: int = None, endTime: int = None) -> List:
        """
        获取K线数据
        
        Args:
            symbol: 交易对（如'BTC-USDT-SWAP'）
            interval: K线间隔（'1m','5m','15m','1H','4H','1D'）
            limit: 获取数量（最大300）
        """
        # OKX K线间隔格式转换
        bar_mapping = {
            '1m': '1m', '5m': '5m', '15m': '15m',
            '1h': '1H', '4h': '4H', '1d': '1D'
        }
        bar = bar_mapping.get(interval.lower(), interval)
        
        params = {
            'instId': symbol,
            'bar': bar,
            'limit': min(limit, 300)
        }
        if endTime:
            params['after'] = str(endTime)
        if startTime:
            params['before'] = str(startTime)
        
        result = self._request('GET', '/api/v5/market/candles', params=params)
        if result['code'] == '0':
            return result.get('data', [])
        return []
    
    # ========== 交易接口 ==========
    
    def set_leverage(self, symbol: str, leverage: int, mgnMode: str = 'cross') -> Dict:
        """
        设置杠杆倍数
        
        Args:
            symbol: 交易对
            leverage: 杠杆倍数
            mgnMode: 保证金模式 cross（全仓）/ isolated（逐仓）
        """
        body = {
            'instId': symbol,
            'lever': str(leverage),
            'mgnMode': mgnMode
        }
        return self._request('POST', '/api/v5/account/set-leverage', body=body, signed=True)
    
    def create_futures_order(self, symbol: str, side: str, order_type: str,
                            quantity: float = None, price: float = None,
                            position_side: str = 'net', reduce_only: bool = False,
                            **kwargs) -> Dict:
        """
        创建合约订单
        
        Args:
            symbol: 交易对（如'BTC-USDT-SWAP'）
            side: 方向 buy/sell
            order_type: 订单类型 market/limit
            quantity: 数量（张数）
            price: 价格（限价单必填）
            position_side: 持仓方向 net/long/short
            reduce_only: 只减仓
        """
        body = {
            'instId': symbol,
            'tdMode': 'cross',  # 全仓模式
            'side': side.lower(),
            'ordType': order_type.lower(),
            'sz': str(quantity) if quantity else str(kwargs.get('sz', 1))
        }
        
        # OKX的持仓方向映射
        if position_side.upper() == 'LONG':
            body['posSide'] = 'long'
        elif position_side.upper() == 'SHORT':
            body['posSide'] = 'short'
        else:
            body['posSide'] = 'net'
        
        if price:
            body['px'] = str(price)
        
        if reduce_only:
            body['reduceOnly'] = 'true'
        
        # 添加其他参数
        body.update(kwargs)
        
        return self._request('POST', '/api/v5/trade/order', body=body, signed=True)
    
    def cancel_all_futures_orders(self, symbol: str) -> Dict:
        """
        取消某交易对的所有合约订单
        
        Args:
            symbol: 交易对（如'BTC-USDT-SWAP'）
            
        Returns:
            取消结果
        """
        body = {
            'instId': symbol
        }
        return self._request('POST', '/api/v5/trade/cancel-all', body=body, signed=True)
    
    def create_stop_loss_order(self, symbol: str, side: str, quantity: float,
                               stop_price: float, price: float = None,
                               futures: bool = False, position_side: str = None) -> Dict:
        """
        创建止损单
        
        Args:
            symbol: 交易对
            side: 方向 (BUY/SELL)
            quantity: 数量
            stop_price: 触发价格
            price: 限价单价格 (不填则为市价止损)
            futures: 是否为合约订单 (OKX中忽略，都是合约)
            position_side: 持仓方向 (LONG/SHORT/net)
        """
        body = {
            'instId': symbol,
            'tdMode': 'cross',
            'side': side.lower(),
            'ordType': 'conditional',  # 条件单
            'sz': str(quantity),
            'slTriggerPx': str(stop_price),  # 止损触发价
            'slOrdPx': str(price) if price else '-1'  # -1表示市价
        }
        
        # 持仓方向
        if position_side:
            if position_side.upper() == 'LONG':
                body['posSide'] = 'long'
            elif position_side.upper() == 'SHORT':
                body['posSide'] = 'short'
            else:
                body['posSide'] = 'net'
        else:
            body['posSide'] = 'net'
        
        return self._request('POST', '/api/v5/trade/order-algo', body=body, signed=True)
    
    def create_take_profit_order(self, symbol: str, side: str, quantity: float,
                                 stop_price: float, price: float = None,
                                 futures: bool = False, position_side: str = None) -> Dict:
        """
        创建止盈单
        
        Args:
            symbol: 交易对
            side: 方向 (BUY/SELL)
            quantity: 数量
            stop_price: 触发价格
            price: 限价单价格 (不填则为市价止盈)
            futures: 是否为合约订单 (OKX中忽略，都是合约)
            position_side: 持仓方向 (LONG/SHORT/net)
        """
        body = {
            'instId': symbol,
            'tdMode': 'cross',
            'side': side.lower(),
            'ordType': 'conditional',
            'sz': str(quantity),
            'tpTriggerPx': str(stop_price),  # 止盈触发价
            'tpOrdPx': str(price) if price else '-1'  # -1表示市价
        }
        
        # 持仓方向
        if position_side:
            if position_side.upper() == 'LONG':
                body['posSide'] = 'long'
            elif position_side.upper() == 'SHORT':
                body['posSide'] = 'short'
            else:
                body['posSide'] = 'net'
        else:
            body['posSide'] = 'net'
        
        return self._request('POST', '/api/v5/trade/order-algo', body=body, signed=True)
    
    def create_trailing_stop_order(self, symbol: str, side: str, quantity: float,
                                   callback_rate: float, activation_price: float = None) -> Dict:
        """
        创建追踪止损单
        
        Args:
            symbol: 交易对
            side: 方向 (BUY/SELL)
            quantity: 数量
            callback_rate: 回调幅度 (0.1 = 0.1%)
            activation_price: 激活价格 (可选)
        """
        body = {
            'instId': symbol,
            'tdMode': 'cross',
            'side': side.lower(),
            'ordType': 'move_order_stop',  # 移动止损
            'sz': str(quantity),
            'callbackRatio': str(callback_rate)
        }
        
        if activation_price:
            body['activePx'] = str(activation_price)
        
        return self._request('POST', '/api/v5/trade/order-algo', body=body, signed=True)
    
    def open_long(self, symbol: str, quantity: float, leverage: int) -> Dict:
        """开多单"""
        # 先设置杠杆
        self.set_leverage(symbol, leverage)
        
        # 开多单
        return self.create_futures_order(
            symbol=symbol,
            side='buy',
            order_type='market',
            quantity=quantity,
            position_side='LONG'
        )
    
    def open_short(self, symbol: str, quantity: float, leverage: int) -> Dict:
        """开空单"""
        # 先设置杠杆
        self.set_leverage(symbol, leverage)
        
        # 开空单
        return self.create_futures_order(
            symbol=symbol,
            side='sell',
            order_type='market',
            quantity=quantity,
            position_side='SHORT'
        )
    
    def close_position(self, symbol: str, position_side: str = 'net') -> Dict:
        """
        平仓
        
        Args:
            symbol: 交易对
            position_side: 持仓方向 net/long/short
        """
        positions = self.get_futures_positions()
        
        for pos in positions:
            if pos['instId'] != symbol:
                continue
            
            pos_amt = float(pos.get('pos', 0))
            if pos_amt == 0:
                continue
            
            # 判断平仓方向
            if pos_amt > 0:  # 多仓，平仓需要卖出
                side = 'sell'
            else:  # 空仓，平仓需要买入
                side = 'buy'
            
            # 平仓
            return self.create_futures_order(
                symbol=symbol,
                side=side,
                order_type='market',
                quantity=abs(pos_amt),
                position_side=position_side,
                reduce_only=True
            )
        
        return {'code': '1', 'msg': 'No position to close'}
    
    def close_all_positions(self, symbol: str = None) -> List[Dict]:
        """平所有仓位"""
        positions = self.get_active_positions()
        results = []
        
        for pos in positions:
            if symbol and pos['instId'] != symbol:
                continue
            
            try:
                result = self.close_position(pos['instId'])
                results.append({
                    'symbol': pos['instId'],
                    'result': result
                })
            except Exception as e:
                results.append({
                    'symbol': pos['instId'],
                    'error': str(e)
                })
        
        return results
    
    def cancel_futures_order(self, symbol: str, order_id: str = None) -> Dict:
        """取消订单"""
        body = {
            'instId': symbol
        }
        if order_id:
            body['ordId'] = order_id
        
        return self._request('POST', '/api/v5/trade/cancel-order', body=body, signed=True)
    
    def cancel_stop_orders(self, symbol: str) -> Dict:
        """取消所有止损止盈订单"""
        # OKX 需要先获取挂单，再逐个取消
        params = {'instId': symbol, 'ordType': 'conditional'}
        result = self._request('GET', '/api/v5/trade/orders-pending', params=params, signed=True)
        
        cancelled_count = 0
        if result['code'] == '0':
            orders = result.get('data', [])
            for order in orders:
                try:
                    self.cancel_futures_order(symbol, order['ordId'])
                    cancelled_count += 1
                except:
                    pass
        
        return {
            'success': True,
            'cancelled_count': cancelled_count
        }
    
    def close_position_partial(self, symbol: str, percentage: float, position_side: str = 'net') -> Dict:
        """部分平仓"""
        if not 0 < percentage <= 100:
            raise ValueError("平仓百分比必须在0-100之间")
        
        positions = self.get_futures_positions()
        
        for pos in positions:
            if pos['instId'] != symbol:
                continue
            
            pos_amt = float(pos.get('pos', 0))
            if pos_amt == 0:
                continue
            
            # 计算平仓数量
            close_quantity = abs(pos_amt) * (percentage / 100.0)
            
            # 判断平仓方向
            side = 'sell' if pos_amt > 0 else 'buy'
            
            return self.create_futures_order(
                symbol=symbol,
                side=side,
                order_type='market',
                quantity=close_quantity,
                position_side=position_side,
                reduce_only=True
            )
        
        return {'code': '1', 'msg': 'No position to close'}
    
    # ========== 资金费率 ==========
    
    def get_funding_rate(self, symbol: str) -> Dict:
        """获取资金费率"""
        params = {'instId': symbol}
        result = self._request('GET', '/api/v5/public/funding-rate', params=params)
        if result['code'] == '0' and result['data']:
            return result['data'][0]
        return {}
    
    def get_current_funding_rate(self, symbol: str) -> Dict:
        """
        获取当前资金费率（兼容方法）
        
        Args:
            symbol: 交易对（如'BTC-USDT-SWAP'）
            
        Returns:
            {'fundingRate': '0.0001', 'fundingTime': 123456789, ...}
        """
        return self.get_funding_rate(symbol)
    
    def get_open_interest(self, symbol: str) -> Dict:
        """
        获取合约持仓量（Open Interest）
        
        Args:
            symbol: 交易对（如'BTC-USDT-SWAP'）
            
        Returns:
            {'openInterest': '123456', 'symbol': 'BTC-USDT-SWAP', 'time': 123456789}
        """
        params = {'instId': symbol}
        result = self._request('GET', '/api/v5/public/open-interest', params=params)
        
        if result['code'] == '0' and result['data']:
            oi = result['data'][0]
            return {
                'openInterest': oi.get('oi', '0'),
                'symbol': symbol,
                'time': int(oi.get('ts', 0))
            }
        return {'openInterest': '0', 'symbol': symbol, 'time': 0}
    
    def get_open_interest_statistics(self, symbol: str, period: str = '5m', limit: int = 30) -> List[Dict]:
        """
        获取合约持仓量历史统计
        
        Args:
            symbol: 交易对（如'BTC-USDT-SWAP'）
            period: 时间周期（5m/15m/30m/1h/2h/4h/6h/12h/1d）
            limit: 返回数量（默认30）
            
        Returns:
            持仓量历史数据列表
            
        注意：OKX没有直接的持仓量历史接口，返回空列表
        """
        # OKX API v5 没有直接的持仓量历史统计接口
        # 可以使用 get_open_interest 多次调用获取，但这里简化处理
        return []
    
    # ========== 工具方法 ==========
    
    def format_symbol(self, symbol: str) -> str:
        """
        将币安格式的交易对转换为OKX格式
        
        例: BTCUSDT -> BTC-USDT-SWAP
        """
        if '-' in symbol:
            return symbol
        
        # 移除USDT后缀
        base = symbol.replace('USDT', '')
        return f"{base}-USDT-SWAP"
    
    def get_futures_account_info(self) -> Dict:
        """
        获取合约账户信息（兼容币安接口格式）
        """
        balance_result = self.get_account_balance()
        
        if balance_result['code'] != '0' or not balance_result['data']:
            return {
                'totalWalletBalance': '0',
                'totalUnrealizedProfit': '0',
                'totalMarginBalance': '0',
                'availableBalance': '0'
            }
        
        account_data = balance_result['data'][0]
        details = account_data.get('details', [])
        
        # 查找USDT资产
        for detail in details:
            if detail['ccy'] == 'USDT':
                return {
                    'totalWalletBalance': detail.get('eq', '0'),  # 总权益
                    'totalUnrealizedProfit': detail.get('upl', '0'),  # 未实现盈亏
                    'totalMarginBalance': detail.get('eq', '0'),  # 保证金余额
                    'availableBalance': detail.get('availBal', '0')  # 可用余额
                }
        
        return {
            'totalWalletBalance': '0',
            'totalUnrealizedProfit': '0',
            'totalMarginBalance': '0',
            'availableBalance': '0'
        }

