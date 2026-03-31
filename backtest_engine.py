"""
Avellaneda-Stoikov Market Making Backtest Engine
Event-driven backtesting system with transaction costs, risk management, and performance analytics
"""

import numpy as np
import pandas as pd
from dataclasses import dataclass, field
from enum import Enum
from typing import List, Dict, Optional, Tuple
from datetime import datetime
import warnings
warnings.filterwarnings('ignore')


# ============================================================================
# EVENT SYSTEM
# ============================================================================

class EventType(Enum):
    """Event types for the backtesting pipeline"""
    MARKET = "MARKET"
    SIGNAL = "SIGNAL"
    ORDER = "ORDER"
    FILL = "FILL"


@dataclass
class MarketEvent:
    """Market data event"""
    timestamp: datetime
    symbol: str
    open: float
    high: float
    low: float
    close: float
    volume: int
    bid: float
    ask: float


@dataclass
class SignalEvent:
    """Trading signal event"""
    timestamp: datetime
    symbol: str
    signal_type: int  # 1 = BUY, -1 = SELL, 0 = HOLD
    strength: float  # Signal strength (0-1)
    metadata: Dict = field(default_factory=dict)


@dataclass
class OrderEvent:
    """Order event"""
    timestamp: datetime
    symbol: str
    order_type: str  # 'MARKET', 'LIMIT'
    direction: int  # 1 = BUY, -1 = SELL
    quantity: int
    price: Optional[float] = None  # None for market orders
    metadata: Dict = field(default_factory=dict)


@dataclass
class FillEvent:
    """Order fill event"""
    timestamp: datetime
    symbol: str
    direction: int  # 1 = BUY, -1 = SELL
    quantity: int
    fill_price: float
    commission: float
    slippage: float
    metadata: Dict = field(default_factory=dict)


# ============================================================================
# TRANSACTION COST MODEL
# ============================================================================

class TransactionCostModel:
    """Model transaction costs including commissions, slippage, and market impact"""
    
    def __init__(
        self,
        commission_rate: float = 0.001,  # 0.1% commission
        slippage_rate: float = 0.0005,  # 0.05% slippage
        market_impact_rate: float = 0.0001,  # 0.01% market impact per share
        min_commission: float = 1.0  # Minimum commission per trade
    ):
        self.commission_rate = commission_rate
        self.slippage_rate = slippage_rate
        self.market_impact_rate = market_impact_rate
        self.min_commission = min_commission
    
    def calculate_costs(
        self,
        price: float,
        quantity: int,
        direction: int,
        volume: int = 1000000
    ) -> Tuple[float, float, float]:
        """
        Calculate transaction costs
        
        Returns:
            Tuple of (commission, slippage, total_cost)
        """
        # Commission
        commission = max(price * quantity * self.commission_rate, self.min_commission)
        
        # Slippage (adverse price movement)
        slippage = price * quantity * self.slippage_rate * abs(direction)
        
        # Market impact (larger orders have more impact)
        market_impact = price * quantity * self.market_impact_rate * (quantity / max(volume, 1))
        
        total_cost = commission + slippage + market_impact
        
        return commission, slippage, total_cost
    
    def adjust_fill_price(
        self,
        price: float,
        direction: int,
        quantity: int,
        volume: int = 1000000
    ) -> float:
        """
        Adjust fill price for slippage and market impact
        
        Args:
            price: Original price
            direction: 1 for buy, -1 for sell
            quantity: Order quantity
            volume: Market volume
        
        Returns:
            Adjusted fill price
        """
        # Slippage moves price against us
        slippage_adjustment = price * self.slippage_rate * direction
        
        # Market impact
        impact_adjustment = price * self.market_impact_rate * (quantity / max(volume, 1)) * direction
        
        return price + slippage_adjustment + impact_adjustment


# ============================================================================
# RISK MANAGER
# ============================================================================

class RiskManager:
    """Risk management system"""
    
    def __init__(
        self,
        max_position_size: int = 1000,
        max_drawdown_pct: float = 0.20,  # 20% max drawdown
        max_exposure_pct: float = 0.50,  # 50% max exposure
        stop_loss_pct: float = 0.05,  # 5% stop loss
        take_profit_pct: float = 0.10,  # 10% take profit
        max_daily_trades: int = 100
    ):
        self.max_position_size = max_position_size
        self.max_drawdown_pct = max_drawdown_pct
        self.max_exposure_pct = max_exposure_pct
        self.stop_loss_pct = stop_loss_pct
        self.take_profit_pct = take_profit_pct
        self.max_daily_trades = max_daily_trades
        
        # Tracking
        self.peak_equity = 0
        self.daily_trades = 0
        self.last_trade_date = None
    
    def check_order_allowed(
        self,
        order: OrderEvent,
        current_position: int,
        current_cash: float,
        current_equity: float,
        current_price: float,
        current_date: datetime
    ) -> Tuple[bool, str]:
        """
        Check if order is allowed under risk constraints
        
        Returns:
            Tuple of (allowed: bool, reason: str)
        """
        # Reset daily trade counter if new day
        if self.last_trade_date != current_date.date():
            self.daily_trades = 0
            self.last_trade_date = current_date.date()
        
        # Check daily trade limit
        if self.daily_trades >= self.max_daily_trades:
            return False, "Daily trade limit reached"
        
        # Check position size limit
        new_position = current_position + (order.direction * order.quantity)
        if abs(new_position) > self.max_position_size:
            return False, f"Position size limit exceeded: {abs(new_position)} > {self.max_position_size}"
        
        # Check exposure limit
        exposure = abs(new_position) * current_price
        if current_equity > 0 and exposure / current_equity > self.max_exposure_pct:
            return False, f"Exposure limit exceeded: {exposure/current_equity:.2%} > {self.max_exposure_pct:.2%}"
        
        # Check drawdown limit
        self.peak_equity = max(self.peak_equity, current_equity)
        if self.peak_equity > 0:
            drawdown = (self.peak_equity - current_equity) / self.peak_equity
            if drawdown > self.max_drawdown_pct:
                return False, f"Max drawdown exceeded: {drawdown:.2%} > {self.max_drawdown_pct:.2%}"
        
        # Check sufficient cash for buy orders
        if order.direction == 1:  # Buy order
            required_cash = order.quantity * current_price
            if required_cash > current_cash:
                return False, f"Insufficient cash: ${required_cash:.2f} > ${current_cash:.2f}"
        
        return True, "Order allowed"
    
    def check_stop_loss_take_profit(
        self,
        entry_price: float,
        current_price: float,
        position: int
    ) -> Optional[int]:
        """
        Check if stop loss or take profit should trigger
        
        Returns:
            Signal type: 1 for take profit (sell), -1 for stop loss (sell), None otherwise
        """
        if position == 0:
            return None
        
        # For long positions
        if position > 0:
            pnl_pct = (current_price - entry_price) / entry_price
            
            if pnl_pct <= -self.stop_loss_pct:
                return -1  # Stop loss - sell
            elif pnl_pct >= self.take_profit_pct:
                return 1  # Take profit - sell
        
        # For short positions
        elif position < 0:
            pnl_pct = (entry_price - current_price) / entry_price
            
            if pnl_pct <= -self.stop_loss_pct:
                return 1  # Stop loss - buy to cover
            elif pnl_pct >= self.take_profit_pct:
                return -1  # Take profit - buy to cover
        
        return None
    
    def update_daily_trades(self):
        """Increment daily trade counter"""
        self.daily_trades += 1


# ============================================================================
# PORTFOLIO MANAGER
# ============================================================================

@dataclass
class Position:
    """Track individual position"""
    symbol: str
    quantity: int
    entry_price: float
    entry_time: datetime
    current_price: float
    unrealized_pnl: float = 0.0
    realized_pnl: float = 0.0


class PortfolioManager:
    """Portfolio management system"""
    
    def __init__(self, initial_capital: float = 100000):
        self.initial_capital = initial_capital
        self.cash = initial_capital
        self.positions: Dict[str, Position] = {}
        self.closed_positions: List[Position] = []
        
        # Tracking
        self.equity_curve: List[float] = [initial_capital]
        self.cash_curve: List[float] = [initial_capital]
        self.drawdown_curve: List[float] = [0.0]
        self.peak_equity = initial_capital
        
        # Trade history
        self.trades: List[Dict] = []
        self.daily_returns: List[float] = []
    
    def update_position(
        self,
        symbol: str,
        fill: FillEvent
    ) -> None:
        """Update position based on fill event"""
        if symbol not in self.positions:
            # New position
            self.positions[symbol] = Position(
                symbol=symbol,
                quantity=fill.quantity * fill.direction,
                entry_price=fill.fill_price,
                entry_time=fill.timestamp,
                current_price=fill.fill_price
            )
        else:
            # Update existing position
            pos = self.positions[symbol]
            
            if fill.direction == 1:  # Buying
                if pos.quantity >= 0:  # Adding to long
                    total_cost = pos.quantity * pos.entry_price + fill.quantity * fill.fill_price
                    total_quantity = pos.quantity + fill.quantity
                    pos.entry_price = total_cost / total_quantity if total_quantity > 0 else 0
                    pos.quantity = total_quantity
                else:  # Covering short
                    cover_quantity = min(abs(pos.quantity), fill.quantity)
                    realized_pnl = (pos.entry_price - fill.fill_price) * cover_quantity
                    pos.realized_pnl += realized_pnl
                    pos.quantity += fill.quantity
                    if pos.quantity == 0:
                        self.closed_positions.append(pos)
                        del self.positions[symbol]
            
            else:  # Selling
                if pos.quantity <= 0:  # Adding to short
                    total_cost = abs(pos.quantity) * pos.entry_price + fill.quantity * fill.fill_price
                    total_quantity = abs(pos.quantity) + fill.quantity
                    pos.entry_price = total_cost / total_quantity if total_quantity > 0 else 0
                    pos.quantity = -total_quantity
                else:  # Selling long
                    sell_quantity = min(pos.quantity, fill.quantity)
                    realized_pnl = (fill.fill_price - pos.entry_price) * sell_quantity
                    pos.realized_pnl += realized_pnl
                    pos.quantity -= fill.quantity
                    if pos.quantity == 0:
                        self.closed_positions.append(pos)
                        del self.positions[symbol]
        
        # Update cash
        trade_value = fill.quantity * fill.fill_price * fill.direction
        self.cash -= trade_value
        self.cash -= fill.commission
        self.cash -= fill.slippage
        
        # Record trade
        self.trades.append({
            'timestamp': fill.timestamp,
            'symbol': symbol,
            'direction': 'BUY' if fill.direction == 1 else 'SELL',
            'quantity': fill.quantity,
            'price': fill.fill_price,
            'commission': fill.commission,
            'slippage': fill.slippage,
            'cash_after': self.cash
        })
    
    def update_market_prices(self, prices: Dict[str, float]) -> None:
        """Update current market prices for all positions"""
        for symbol, position in self.positions.items():
            if symbol in prices:
                position.current_price = prices[symbol]
                position.unrealized_pnl = (
                    (position.current_price - position.entry_price) * position.quantity
                )
    
    def calculate_equity(self) -> float:
        """Calculate total portfolio equity"""
        equity = self.cash
        for position in self.positions.values():
            equity += position.quantity * position.current_price
        return equity
    
    def update_equity_curve(self) -> None:
        """Update equity curve and drawdown"""
        equity = self.calculate_equity()
        self.equity_curve.append(equity)
        self.cash_curve.append(self.cash)
        
        # Update peak and drawdown
        self.peak_equity = max(self.peak_equity, equity)
        drawdown = (self.peak_equity - equity) / self.peak_equity if self.peak_equity > 0 else 0
        self.drawdown_curve.append(drawdown)
        
        # Calculate daily return
        if len(self.equity_curve) > 1:
            daily_return = (equity - self.equity_curve[-2]) / self.equity_curve[-2]
            self.daily_returns.append(daily_return)
    
    def get_position_summary(self) -> Dict:
        """Get summary of current positions"""
        return {
            'total_positions': len(self.positions),
            'long_positions': sum(1 for p in self.positions.values() if p.quantity > 0),
            'short_positions': sum(1 for p in self.positions.values() if p.quantity < 0),
            'total_unrealized_pnl': sum(p.unrealized_pnl for p in self.positions.values()),
            'total_realized_pnl': sum(p.realized_pnl for p in self.positions.values()),
            'positions': {
                symbol: {
                    'quantity': pos.quantity,
                    'entry_price': pos.entry_price,
                    'current_price': pos.current_price,
                    'unrealized_pnl': pos.unrealized_pnl,
                    'realized_pnl': pos.realized_pnl
                }
                for symbol, pos in self.positions.items()
            }
        }


# ============================================================================
# PERFORMANCE ANALYTICS
# ============================================================================

class PerformanceAnalytics:
    """Calculate performance metrics"""
    
    def __init__(self, portfolio: PortfolioManager, risk_free_rate: float = 0.02):
        self.portfolio = portfolio
        self.risk_free_rate = risk_free_rate
    
    def calculate_metrics(self) -> Dict:
        """Calculate comprehensive performance metrics"""
        equity_curve = np.array(self.portfolio.equity_curve)
        daily_returns = np.array(self.portfolio.daily_returns) if self.portfolio.daily_returns else np.array([0])
        
        # Basic metrics
        initial_equity = self.portfolio.initial_capital
        final_equity = equity_curve[-1] if len(equity_curve) > 0 else initial_equity
        total_return = (final_equity - initial_equity) / initial_equity
        
        # Annualized metrics
        trading_days = len(equity_curve)
        years = trading_days / 252 if trading_days > 0 else 1
        annualized_return = (1 + total_return) ** (1 / years) - 1 if years > 0 else 0
        
        # Risk metrics
        volatility = np.std(daily_returns) * np.sqrt(252) if len(daily_returns) > 1 else 0
        downside_returns = daily_returns[daily_returns < 0]
        downside_volatility = np.std(downside_returns) * np.sqrt(252) if len(downside_returns) > 1 else 0
        
        # Sharpe ratio
        excess_return = annualized_return - self.risk_free_rate
        sharpe_ratio = excess_return / volatility if volatility > 0 else 0
        
        # Sortino ratio
        sortino_ratio = excess_return / downside_volatility if downside_volatility > 0 else 0
        
        # Drawdown metrics
        drawdown_curve = np.array(self.portfolio.drawdown_curve)
        max_drawdown = np.max(drawdown_curve) if len(drawdown_curve) > 0 else 0
        
        # Calmar ratio
        calmar_ratio = annualized_return / max_drawdown if max_drawdown > 0 else 0
        
        # Trade metrics
        trades = self.portfolio.trades
        total_trades = len(trades)
        
        if total_trades > 0:
            # Win rate
            winning_trades = [t for t in trades if t.get('pnl', 0) > 0]
            losing_trades = [t for t in trades if t.get('pnl', 0) < 0]
            win_rate = len(winning_trades) / total_trades
            
            # Profit factor
            gross_profit = sum(t.get('pnl', 0) for t in winning_trades)
            gross_loss = abs(sum(t.get('pnl', 0) for t in losing_trades))
            profit_factor = gross_profit / gross_loss if gross_loss > 0 else float('inf')
            
            # Average trade
            avg_trade_pnl = sum(t.get('pnl', 0) for t in trades) / total_trades
            
            # Best and worst trades
            best_trade = max((t.get('pnl', 0) for t in trades), default=0)
            worst_trade = min((t.get('pnl', 0) for t in trades), default=0)
            
            # Average holding period (simplified)
            avg_holding_period = trading_days / total_trades if total_trades > 0 else 0
        else:
            win_rate = 0
            profit_factor = 0
            avg_trade_pnl = 0
            best_trade = 0
            worst_trade = 0
            avg_holding_period = 0
        
        # Commission and slippage costs
        total_commission = sum(t.get('commission', 0) for t in trades)
        total_slippage = sum(t.get('slippage', 0) for t in trades)
        total_transaction_costs = total_commission + total_slippage
        
        # Position metrics
        position_summary = self.portfolio.get_position_summary()
        
        return {
            # Return metrics
            'total_return': total_return,
            'total_return_pct': total_return * 100,
            'annualized_return': annualized_return,
            'annualized_return_pct': annualized_return * 100,
            
            # Risk metrics
            'volatility': volatility,
            'volatility_pct': volatility * 100,
            'sharpe_ratio': sharpe_ratio,
            'sortino_ratio': sortino_ratio,
            'max_drawdown': max_drawdown,
            'max_drawdown_pct': max_drawdown * 100,
            'calmar_ratio': calmar_ratio,
            
            # Trade metrics
            'total_trades': total_trades,
            'win_rate': win_rate,
            'win_rate_pct': win_rate * 100,
            'profit_factor': profit_factor,
            'avg_trade_pnl': avg_trade_pnl,
            'best_trade': best_trade,
            'worst_trade': worst_trade,
            'avg_holding_period_days': avg_holding_period,
            
            # Cost metrics
            'total_commission': total_commission,
            'total_slippage': total_slippage,
            'total_transaction_costs': total_transaction_costs,
            'cost_as_pct_of_return': (total_transaction_costs / abs(total_return * initial_equity)) if total_return != 0 else 0,
            
            # Portfolio metrics
            'initial_capital': initial_equity,
            'final_equity': final_equity,
            'peak_equity': self.portfolio.peak_equity,
            'current_cash': self.portfolio.cash,
            'total_unrealized_pnl': position_summary['total_unrealized_pnl'],
            'total_realized_pnl': position_summary['total_realized_pnl'],
            
            # Position metrics
            'open_positions': position_summary['total_positions'],
            'long_positions': position_summary['long_positions'],
            'short_positions': position_summary['short_positions'],
            
            # Time metrics
            'trading_days': trading_days,
            'years': years
        }
    
    def get_equity_curve(self) -> List[float]:
        """Get equity curve"""
        return self.portfolio.equity_curve
    
    def get_drawdown_curve(self) -> List[float]:
        """Get drawdown curve"""
        return self.portfolio.drawdown_curve
    
    def get_daily_returns(self) -> List[float]:
        """Get daily returns"""
        return self.portfolio.daily_returns


# ============================================================================
# AVELLANEDA-STOIKOV MARKET MAKING STRATEGY
# ============================================================================

class AvellanedaStoikovStrategy:
    """Avellaneda-Stoikov market making strategy"""
    
    def __init__(
        self,
        gamma: float = 0.1,
        A: float = 1.0,
        k: float = 1.0,
        sigma: float = 0.2,
        T: float = 1.0,
        inventory_limit: int = 500
    ):
        self.gamma = gamma
        self.A = A
        self.k = k
        self.sigma = sigma
        self.T = T
        self.inventory_limit = inventory_limit
    
    def optimal_spread(self, t: float, q: int, sigma: float) -> float:
        """Calculate optimal spread"""
        tau = self.T - t
        if tau <= 0:
            return 0
        return (2 / self.gamma) * np.log(1 + self.gamma / self.k) + \
               (self.gamma * sigma**2 * tau) / 2
    
    def optimal_reservation_price(self, S: float, t: float, q: int, sigma: float) -> float:
        """Calculate reservation price (midprice adjustment for inventory)"""
        tau = self.T - t
        if tau <= 0:
            return S
        return S - q * self.gamma * sigma**2 * tau
    
    def compute_spreads(self, S: float, t: float, q: int, sigma: float) -> Tuple[float, float, float]:
        """Compute bid and ask spreads"""
        spread = self.optimal_spread(t, q, sigma)
        r_opt = self.optimal_reservation_price(S, t, q, sigma)
        
        bid = r_opt - spread / 2
        ask = r_opt + spread / 2
        
        return bid, ask, spread
    
    def generate_signal(
        self,
        market_event: MarketEvent,
        current_position: int,
        current_time_idx: int,
        total_time_steps: int
    ) -> SignalEvent:
        """Generate trading signal based on Avellaneda-Stoikov model"""
        S = market_event.close
        t = current_time_idx / total_time_steps  # Normalized time
        
        # Compute optimal spreads
        bid, ask, spread = self.compute_spreads(S, t, current_position, self.sigma)
        
        # Order arrival intensity
        spread_width = ask - bid
        bid_intensity = self.A * np.exp(-self.k * spread_width)
        ask_intensity = self.A * np.exp(-self.k * spread_width)
        
        # Generate signal based on inventory and market conditions
        signal_type = 0
        strength = 0.0
        
        # If we have too much inventory, prefer to sell
        if current_position > self.inventory_limit * 0.7:
            signal_type = -1  # Sell signal
            strength = min(1.0, current_position / self.inventory_limit)
        
        # If we have too little inventory (or short), prefer to buy
        elif current_position < -self.inventory_limit * 0.7:
            signal_type = 1  # Buy signal
            strength = min(1.0, abs(current_position) / self.inventory_limit)
        
        # Otherwise, use order arrival probabilities
        else:
            np.random.seed(42 + current_time_idx)
            rand = np.random.random()
            
            if rand < bid_intensity * 0.01 and current_position < self.inventory_limit:
                signal_type = 1  # Buy signal
                strength = bid_intensity * 0.01
            elif rand < (bid_intensity + ask_intensity) * 0.01 and current_position > -self.inventory_limit:
                signal_type = -1  # Sell signal
                strength = ask_intensity * 0.01
        
        return SignalEvent(
            timestamp=market_event.timestamp,
            symbol=market_event.symbol,
            signal_type=signal_type,
            strength=strength,
            metadata={
                'bid': bid,
                'ask': ask,
                'spread': spread,
                'reservation_price': self.optimal_reservation_price(S, t, current_position, self.sigma),
                'bid_intensity': bid_intensity,
                'ask_intensity': ask_intensity,
                'inventory': current_position
            }
        )


# ============================================================================
# EVENT-DRIVEN BACKTEST ENGINE
# ============================================================================

class EventDrivenBacktestEngine:
    """Event-driven backtesting engine"""
    
    def __init__(
        self,
        data: pd.DataFrame,
        strategy: AvellanedaStoikovStrategy,
        initial_capital: float = 100000,
        transaction_cost_model: Optional[TransactionCostModel] = None,
        risk_manager: Optional[RiskManager] = None
    ):
        self.data = data
        self.strategy = strategy
        self.initial_capital = initial_capital
        
        # Initialize components
        self.transaction_cost_model = transaction_cost_model or TransactionCostModel()
        self.risk_manager = risk_manager or RiskManager()
        self.portfolio = PortfolioManager(initial_capital)
        
        # Event queues
        self.market_events: List[MarketEvent] = []
        self.signal_events: List[SignalEvent] = []
        self.order_events: List[OrderEvent] = []
        self.fill_events: List[FillEvent] = []
        
        # Results
        self.results: Optional[Dict] = None
    
    def _create_market_events(self) -> None:
        """Create market events from data"""
        for idx, row in self.data.iterrows():
            # Estimate bid-ask spread from high-low
            spread = (row['High'] - row['Low']) / row['Close']
            spread = max(spread, 0.0001)  # Minimum spread
            
            mid_price = row['Close']
            bid = mid_price * (1 - spread / 2)
            ask = mid_price * (1 + spread / 2)
            
            market_event = MarketEvent(
                timestamp=idx if isinstance(idx, datetime) else datetime.now(),
                symbol='ASSET',
                open=row['Open'],
                high=row['High'],
                low=row['Low'],
                close=row['Close'],
                volume=int(row['Volume']) if 'Volume' in row else 1000000,
                bid=bid,
                ask=ask
            )
            self.market_events.append(market_event)
    
    def _process_market_event(self, market_event: MarketEvent, time_idx: int) -> None:
        """Process market event and generate signal"""
        # Get current position
        current_position = 0
        if 'ASSET' in self.portfolio.positions:
            current_position = self.portfolio.positions['ASSET'].quantity
        
        # Generate signal
        signal = self.strategy.generate_signal(
            market_event,
            current_position,
            time_idx,
            len(self.market_events)
        )
        
        if signal.signal_type != 0:
            self.signal_events.append(signal)
    
    def _process_signal_event(self, signal: SignalEvent) -> None:
        """Process signal event and create order"""
        # Determine order quantity based on signal strength
        base_quantity = 10  # Base order size
        quantity = int(base_quantity * signal.strength)
        quantity = max(1, quantity)  # At least 1 share
        
        # Create order
        order = OrderEvent(
            timestamp=signal.timestamp,
            symbol=signal.symbol,
            order_type='MARKET',
            direction=signal.signal_type,
            quantity=quantity,
            metadata=signal.metadata
        )
        
        # Check risk constraints
        current_position = 0
        if signal.symbol in self.portfolio.positions:
            current_position = self.portfolio.positions[signal.symbol].quantity
        
        current_equity = self.portfolio.calculate_equity()
        allowed, reason = self.risk_manager.check_order_allowed(
            order,
            current_position,
            self.portfolio.cash,
            current_equity,
            signal.metadata.get('ask' if signal.signal_type == 1 else 'bid', 0),
            signal.timestamp
        )
        
        if allowed:
            self.order_events.append(order)
            self.risk_manager.update_daily_trades()
    
    def _process_order_event(self, order: OrderEvent) -> None:
        """Process order event and create fill"""
        # Get market price
        market_event = next(
            (me for me in self.market_events if me.timestamp == order.timestamp),
            None
        )
        
        if market_event is None:
            return
        
        # Determine fill price
        if order.direction == 1:  # Buy
            fill_price = market_event.ask
        else:  # Sell
            fill_price = market_event.bid
        
        # Adjust for slippage
        fill_price = self.transaction_cost_model.adjust_fill_price(
            fill_price,
            order.direction,
            order.quantity,
            market_event.volume
        )
        
        # Calculate costs
        commission, slippage, total_cost = self.transaction_cost_model.calculate_costs(
            fill_price,
            order.quantity,
            order.direction,
            market_event.volume
        )
        
        # Create fill event
        fill = FillEvent(
            timestamp=order.timestamp,
            symbol=order.symbol,
            direction=order.direction,
            quantity=order.quantity,
            fill_price=fill_price,
            commission=commission,
            slippage=slippage,
            metadata=order.metadata
        )
        
        self.fill_events.append(fill)
    
    def _process_fill_event(self, fill: FillEvent) -> None:
        """Process fill event and update portfolio"""
        self.portfolio.update_position(fill.symbol, fill)
    
    def run(self) -> Dict:
        """Run the backtest"""
        print("🚀 Starting event-driven backtest...")
        
        # Create market events
        self._create_market_events()
        print(f"📊 Created {len(self.market_events)} market events")
        
        # Main event loop
        for time_idx, market_event in enumerate(self.market_events):
            # Update portfolio with current prices
            self.portfolio.update_market_prices({
                market_event.symbol: market_event.close
            })
            
            # Process market event
            self._process_market_event(market_event, time_idx)
            
            # Process signal events
            while self.signal_events:
                signal = self.signal_events.pop(0)
                self._process_signal_event(signal)
            
            # Process order events
            while self.order_events:
                order = self.order_events.pop(0)
                self._process_order_event(order)
            
            # Process fill events
            while self.fill_events:
                fill = self.fill_events.pop(0)
                self._process_fill_event(fill)
            
            # Update equity curve
            self.portfolio.update_equity_curve()
        
        # Calculate performance metrics
        analytics = PerformanceAnalytics(self.portfolio)
        self.results = analytics.calculate_metrics()
        
        # Add equity curve and drawdown curve to results
        self.results['equity_curve'] = analytics.get_equity_curve()
        self.results['drawdown_curve'] = analytics.get_drawdown_curve()
        self.results['daily_returns'] = analytics.get_daily_returns()
        self.results['trades'] = self.portfolio.trades
        self.results['position_summary'] = self.portfolio.get_position_summary()
        
        print(f"✅ Backtest completed!")
        print(f"📈 Total Return: {self.results['total_return_pct']:.2f}%")
        print(f"📊 Sharpe Ratio: {self.results['sharpe_ratio']:.2f}")
        print(f"📉 Max Drawdown: {self.results['max_drawdown_pct']:.2f}%")
        print(f"🎯 Win Rate: {self.results['win_rate_pct']:.2f}%")
        print(f"💰 Final Equity: ${self.results['final_equity']:,.2f}")
        
        return self.results


# ============================================================================
# CONVENIENCE FUNCTION
# ============================================================================

def run_backtest(
    data: pd.DataFrame,
    gamma: float = 0.1,
    A: float = 1.0,
    k: float = 1.0,
    sigma: float = 0.2,
    initial_capital: float = 100000,
    inventory_limit: int = 500,
    commission_rate: float = 0.001,
    slippage_rate: float = 0.0005,
    max_position_size: int = 1000,
    max_drawdown_pct: float = 0.20
) -> Dict:
    """
    Convenience function to run a backtest
    
    Args:
        data: DataFrame with OHLCV data
        gamma: Risk aversion coefficient
        A: Order arrival intensity parameter
        k: Order intensity decay parameter
        sigma: Volatility
        initial_capital: Starting capital
        inventory_limit: Maximum inventory allowed
        commission_rate: Commission rate (e.g., 0.001 for 0.1%)
        slippage_rate: Slippage rate (e.g., 0.0005 for 0.05%)
        max_position_size: Maximum position size
        max_drawdown_pct: Maximum drawdown percentage
    
    Returns:
        Dictionary with backtest results
    """
    # Create strategy
    T = len(data) / 252  # Time horizon in years
    strategy = AvellanedaStoikovStrategy(
        gamma=gamma,
        A=A,
        k=k,
        sigma=sigma,
        T=T,
        inventory_limit=inventory_limit
    )
    
    # Create transaction cost model
    transaction_cost_model = TransactionCostModel(
        commission_rate=commission_rate,
        slippage_rate=slippage_rate
    )
    
    # Create risk manager
    risk_manager = RiskManager(
        max_position_size=max_position_size,
        max_drawdown_pct=max_drawdown_pct
    )
    
    # Create and run backtest engine
    engine = EventDrivenBacktestEngine(
        data=data,
        strategy=strategy,
        initial_capital=initial_capital,
        transaction_cost_model=transaction_cost_model,
        risk_manager=risk_manager
    )
    
    return engine.run()
