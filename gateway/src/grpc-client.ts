import * as grpc from '@grpc/grpc-js';
import * as protoLoader from '@grpc/proto-loader';
import * as path from 'path';

export class GrpcRouterClient {
  private client: any;

  constructor(address: string) {
    const protoPath = path.join(__dirname, '../../grpc/router.proto');
    const packageDefinition = protoLoader.loadSync(protoPath, {
      keepCase: true,
      longs: String,
      enums: String,
      defaults: true,
      oneofs: true,
    });
    const protoDescriptor = grpc.loadPackageDefinition(packageDefinition) as any;
    const routerPackage = protoDescriptor.router;
    this.client = new routerPackage.RouterService(address, grpc.credentials.createInsecure());
  }

  predict(text: string): Promise<any> {
    return new Promise((resolve, reject) => {
      this.client.Predict({ text }, (err: any, response: any) => {
        if (err) {
          reject(err);
        } else {
          resolve(response);
        }
      });
    });
  }

  healthCheck(): Promise<any> {
    return new Promise((resolve, reject) => {
      this.client.HealthCheck({}, (err: any, response: any) => {
        if (err) {
          reject(err);
        } else {
          resolve(response);
        }
      });
    });
  }
}
