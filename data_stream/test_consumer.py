"""
Kafka Consumer Test
Verify Kafka stream locally
"""

from kafka import KafkaConsumer
import json
import sys

def test_kafka_stream():
    """Test Kafka consumer for market_prices topic"""
    print("🔍 Starting Kafka consumer test...")
    print("📡 Connecting to topic: market_prices")
    print("⏳ Waiting for messages... (Press Ctrl+C to stop)")
    
    try:
        consumer = KafkaConsumer(
            'market_prices',
            bootstrap_servers=['localhost:9092'],
            value_deserializer=lambda x: json.loads(x.decode('utf-8')),
            auto_offset_reset='latest',  # Only consume new messages
            group_id='test_consumer_group'
        )
        
        message_count = 0
        
        for message in consumer:
            message_count += 1
            data = message.value
            
            print(f"\n📨 Message {message_count} received:")
            print(f"   🏢 Ticker: {data['ticker']}")
            print(f"   💰 Price: ${data['price']:.2f}")
            print(f"   📊 Volume: {data['volume']:,}")
            print(f"   🕐 Timestamp: {data['timestamp']}")
            print(f"   📅 Fetched: {data['fetch_time']}")
            
    except KeyboardInterrupt:
        print(f"\n🛑 Consumer stopped. Received {message_count} messages total.")
    except Exception as e:
        print(f"❌ Consumer error: {e}")
        print("Make sure Kafka is running: docker-compose up -d")

if __name__ == "__main__":
    test_kafka_stream()