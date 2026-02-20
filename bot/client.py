from __future__ import annotations

import hashlib
import hmac
import logging
import time
import urllib.parse
from typing import Any,Dict,Optional

import requests
logger=logging.getLogger("trading_bot.client")

BASE_URL = "https://testnet.binancefuture.com"
RECV_WINDOW = 5000 

class BinanceAPIError(Exception):
    def __init__(self, status_code: int, error_code: int, error_message: str):
        super().__init__(error_message,status_code,error_code)
        self.status_code = status_code
        self.error_code = error_code
        self.error_message = error_message
    def __str__(self):
        return f"{self.error_code}: {self.error_message}"
        

class BinanceFuturesClient:
    def __init__(self,api_key:str,api_secret:str,base_url:str=BASE_URL,timeout:int=10):
        if not api_key or not api_secret:
            raise ValueError("api_key and api_secret must not be empty.")
        self._api_key = api_key
        self._api_secret = api_secret.encode()  # bytes for hmac
        self._base_url = base_url.rstrip("/")
        self._timeout = timeout
        self._session = requests.Session()
        self._session.headers.update({"X-MBX-APIKEY": api_key})
        logger.info("BinanceFuturesClient initialised — base URL: %s", self._base_url)

    #helper functions
    def _timestamp(self)->int:
        return int(time.time()*1000)  #return current UTC timestamp in mm

    def _sign(self,params:Dict[str,Any])->str:
        """Generate a signature for the request."""
        query_string=urllib.parse.urlencode(params)
        signature=hmac.new(self,_api_secret,query_string.encode(),hashlib.sha256).hexdigest()
        return signature
    
    def _request(
        self,method:str,endpoints:str,params:Optional[Dict[str,Any]]=None,signed:bool=True
    )->Any:
        """Make a request to the Binance API."""
        params=params or {}
        if signed:
            params["timestamp"]=self._timestamp()
            params["recvWindow"]=RECV_WINDOW
            params["signature"]=self._sign(params)
        url=f"{self._base_url}{endpoint}"
        logger.debug("→ %s %s | params: %s", method, url, self._sanitise(params))
        
        try:
            if method =="GET":
                response=self._session.get(url,params=params,timeout=self._timeout)
            elif method =="POST":
                response=self._session.post(url,data=params,timeout=self._timeout)
            elif method =="DELETE":
                response=self._session.delete(url,params=params,timeout=self._timeout)
            else:
                raise ValueError("Invalid method: %s" % method)
        except requests.exceptions.Timeout:
            logger.error("Request timed out: %s %s", method, url)
            raise
        except requests.exceptions.ConnectionError as exc:
            logger.error("Connection error: %s", exc)
            raise
        logger.debug(
            "← HTTP %s | %s %s | body: %.500s",
            response.status_code,
            method,
            url,
            response.text,
        )
        return self._handle_response(response)
    @staticmethod
    def _sanitise(params: Dict[str, Any]) -> Dict[str, Any]:
        safe = dict(params)
        if "signature" in safe:
            safe["signature"] = "***"
        return safe

    @staticmethod
    def _handle_response(response: requests.Response) -> Any:
       
        try:
            data = response.json()
        except ValueError:
            response.raise_for_status()
            return response.text

        # Binance returns error objects with a numeric 'code' < 0
        if isinstance(data, dict) and "code" in data and data["code"] < 0:
            raise BinanceAPIError(
                data.get("msg", "Unknown API error"),
                code=data["code"],
                status_code=response.status_code,
            )

        if not response.ok:
            raise BinanceAPIError(
                f"HTTP error {response.status_code}: {response.text}",
                status_code=response.status_code,
            )

        return data

# public api methods

def get_server_time(self)->Dict[str,int]:
    return self._request("GET","/fapi/v1/time",signed=False) 

def get_exhanged_info(self)->Dit[str,Any]:
    return self._request("GET","/fapi/v1/exchangeInfo",signed=False)

def get_account(self)->Dit[str,Any]:
    return self._request("GET","/fapi/v2/account",signed=True)

def place_order(self,**kwargs)->Dit[str,Any]:
    logger.info(
            "Placing order | symbol=%s side=%s type=%s qty=%s price=%s",
            kwargs.get("symbol"),
            kwargs.get("side"),
            kwargs.get("type"),
            kwargs.get("quantity"),
            kwargs.get("price", "N/A"),)
    response = self._request("POST", "/fapi/v1/order", params=kwargs)
    logger.info("Order placed successfully | orderId=%s status=%s", response.get("orderId"), response.get("status"))
    return response

def cancel_order(self, symbol: str, order_id: int) -> Dict[str, Any]:
    params = {"symbol": symbol, "orderId": order_id}
    return self._request("DELETE", "/fapi/v1/order", params=params)

def get_open_orders(self, symbol: Optional[str] = None) -> list:
    params = {}
    if symbol:
        params["symbol"] = symbol
    return self._request("GET", "/fapi/v1/openOrders", params=params)

def get_order(self, symbol: str, order_id: int) -> Dict[str, Any]:
       
        params = {"symbol": symbol, "orderId": order_id}
        return self._request("GET", "/fapi/v1/order", params=params)

            

